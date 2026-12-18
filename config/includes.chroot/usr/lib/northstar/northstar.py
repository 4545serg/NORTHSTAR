#!/usr/bin/python3
import os, sys, json, sqlite3, hashlib, zipfile, shutil, tempfile, subprocess, urllib.request, urllib.error, math, csv, stat, re, threading
from pathlib import Path
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GdkPixbuf, GLib

APP = "NORTHSTAR"
HOME = Path.home()
DATA = Path(os.environ.get("XDG_DATA_HOME", HOME / ".local/share")) / "northstar"
RES = DATA / "resources"
DOCS = DATA / "library"
MODELS = DATA / "models"
DB = DATA / "library.sqlite3"
for p in (DATA, RES, DOCS, MODELS): p.mkdir(parents=True, exist_ok=True)

CSS = b"""
window { background:#10140f; color:#c5d6a0; font-family:monospace; }
headerbar, notebook header { background:#171d14; color:#9bbc0f; }
button { background:#1a2118; color:#9bbc0f; border:1px solid #64764a; border-radius:2px; padding:7px; }
entry, textview, treeview { background:#090d09; color:#c5d6a0; }
label { color:#c5d6a0; }
"""
provider=Gtk.CssProvider()
provider.load_from_data(CSS)
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

def db():
    c=sqlite3.connect(DB)
    c.execute("CREATE VIRTUAL TABLE IF NOT EXISTS docs USING fts5(title, path UNINDEXED, body)")
    c.execute("CREATE TABLE IF NOT EXISTS chat_history (id INTEGER PRIMARY KEY AUTOINCREMENT, role TEXT NOT NULL, content TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
    c.commit()
    return c

def add_document(path):
    path=Path(path)
    try:
        if path.suffix.lower() == ".pdf":
            text=subprocess.run(["pdftotext", str(path), "-"],capture_output=True,text=True,timeout=60).stdout
        elif path.suffix.lower() in (".txt",".md",".rst",".csv",".log"):
            text=path.read_text(errors="ignore")
        else: return False
        if not text.strip(): return False
        c=db()
        c.execute("DELETE FROM docs WHERE path=?", (str(path),))
        c.execute("INSERT INTO docs(title,path,body) VALUES(?,?,?)",(path.name,str(path),text[:2_000_000]))
        c.commit(); c.close()
        return True
    except Exception: return False

def button(label, fn):
    b=Gtk.Button(label=label); b.connect("clicked",fn); return b

class Northstar(Gtk.Window):
    def __init__(self):
        super().__init__(title="NORTHSTAR // OFFLINE FIELD CONSOLE")
        self.set_default_size(1100,720); self.set_position(Gtk.WindowPosition.CENTER)
        outer=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8)
        self.add(outer)
        top=Gtk.Box(spacing=12); top.set_border_width(14)
        top.pack_start(Gtk.Label(label="✦  NORTHSTAR",xalign=0),True,True,0)
        top.pack_end(Gtk.Label(label="LOCAL MODE  /  NO UPLINK"),False,False,0)
        outer.pack_start(top,False,False,0)
        self.tabs=Gtk.Notebook(); outer.pack_start(self.tabs,True,True,8)
        self.add_home(); self.add_ai(); self.add_library(); self.add_maps(); self.add_resources()
        self.status=Gtk.Label(label="SYSTEM READY // RESOURCES ARE LOCAL ONLY",xalign=0)
        self.status.set_margin_top(8); self.status.set_margin_bottom(8); self.status.set_margin_start(12); self.status.set_margin_end(12); outer.pack_end(self.status,False,False,0)
    def page(self,title):
        box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=10); box.set_border_width(18)
        self.tabs.append_page(box,Gtk.Label(label=title)); return box
    def msg(self,s):
        self.status.set_text(s)
    def add_home(self):
        p=self.page("OVERVIEW")
        p.pack_start(Gtk.Label(label="NORTHSTAR FIELD SYSTEM",xalign=0),False,False,0)
        p.pack_start(Gtk.Label(label="OFFLINE CAPABLE  •  LOCAL DATA  •  USB EXPANSION",xalign=0),False,False,0)
        grid=Gtk.Grid(column_spacing=12,row_spacing=12); p.pack_start(grid,False,False,12)
        items=[("LOCAL AI","Import a GGUF model and configure llama.cpp."),
               ("KNOWLEDGE","Index and search local documents and reference packs."),
               ("OFFLINE MAPS","Open locally imported MBTiles map databases."),
               ("RESOURCE BAY","Verify and import NORTHSTAR resource bundles from USB.")]
        for i,(a,b) in enumerate(items):
            frame=Gtk.Frame(label=a); lab=Gtk.Label(label=b,wrap=True,xalign=0); lab.set_margin_top(12); lab.set_margin_bottom(12); lab.set_margin_start(12); lab.set_margin_end(12)
            frame.add(lab); grid.attach(frame,i%2,i//2,1,1)
        p.pack_start(Gtk.Label(label="No model, map pack or encyclopedia is bundled by default. Add resources locally from USB.",xalign=0,wrap=True),False,False,16)
    def add_ai(self):
        p=self.page("LOCAL AI")
        p.pack_start(Gtk.Label(label="LOCAL MODEL CHAT  //  llama.cpp server on 127.0.0.1",xalign=0),False,False,0)
        row=Gtk.Box(spacing=8); p.pack_start(row,False,False,0)
        self.model=Gtk.ComboBoxText()
        for f in sorted(MODELS.glob("*.gguf")): self.model.append_text(str(f))
        if len(list(MODELS.glob("*.gguf"))): self.model.set_active(0)
        row.pack_start(self.model,True,True,0)
        row.pack_start(button("START MODEL",self.start_model),False,False,0)
        row.pack_start(button("STOP",self.stop_model),False,False,0)
        self.ai_status=Gtk.Label(label="MODEL OFFLINE",xalign=0); p.pack_start(self.ai_status,False,False,0)
        self.ai_log=Gtk.TextView(); self.ai_log.set_editable(False); self.ai_log.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        sw=Gtk.ScrolledWindow(); sw.add(self.ai_log); p.pack_start(sw,True,True,0)
        inp=Gtk.Box(spacing=8); self.ai_input=Gtk.Entry(); self.ai_input.set_placeholder_text("Ask your local model…")
        self.ai_input.set_sensitive(False); self.ai_input.connect("activate",self.ask_ai)
        inp.pack_start(self.ai_input,True,True,0); inp.pack_start(button("SEND",self.ask_ai),False,False,0); p.pack_start(inp,False,False,0)
        self.server=None
        c=db(); rows=c.execute("SELECT role,content FROM chat_history ORDER BY id DESC LIMIT 30").fetchall(); c.close()
        self.chat_messages=[{"role":r,"content":v} for r,v in reversed(rows)]
        for item in self.chat_messages: self.ai_write(("YOU: " if item["role"]=="user" else "NORTHSTAR: ")+item["content"])
        p.pack_start(Gtk.Label(label="History and document retrieval remain on this device. No cloud fallback.",xalign=0,wrap=True),False,False,0)
    def ai_write(self,s):
        b=self.ai_log.get_buffer(); b.insert(b.get_end_iter(),s+"\n\n")
    def save_chat(self,role,content):
        c=db(); c.execute("INSERT INTO chat_history(role,content) VALUES(?,?)",(role,content)); c.commit(); c.close()
    def retrieve_local_context(self,query):
        tokens=re.findall(r"[A-Za-z0-9_]{2,}",query)[:12]
        if not tokens: return []
        match=" OR ".join('"'+t+'"' for t in tokens)
        try:
            c=db(); rows=c.execute("SELECT title,path,snippet(docs,2,'[',']','…',20) FROM docs WHERE docs MATCH ? LIMIT 5",(match,)).fetchall(); c.close()
            return rows
        except Exception: return []
    def start_model(self,*_):
        model=self.model.get_active_text()
        if not model or not Path(model).is_file(): self.msg("AI: import a .gguf model in RESOURCE BAY first"); return
        binary="/usr/local/bin/llama-server"
        if not Path(binary).is_file(): binary=shutil.which("llama-server")
        if not binary: self.ai_status.set_text("FAILED // SERVER MISSING"); self.msg("llama-server is missing"); return
        self.stop_model()
        try:
            self.ai_status.set_text("STARTING LOCAL MODEL…"); self.ai_input.set_sensitive(False)
            threads=max(1,min(8,os.cpu_count() or 2))
            self.server=subprocess.Popen([binary,"-m",model,"--host","127.0.0.1","--port","8080","--ctx-size","4096","--threads",str(threads)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            GLib.timeout_add(1000,self.check_ai_server)
        except Exception as e: self.ai_status.set_text("FAILED"); self.msg("AI start failed: "+str(e))
    def check_ai_server(self):
        if not self.server or self.server.poll() is not None:
            self.ai_status.set_text("FAILED // PROCESS EXITED"); self.ai_input.set_sensitive(False); return False
        try:
            with urllib.request.urlopen("http://127.0.0.1:8080/health",timeout=1) as response:
                if response.status==200:
                    self.ai_status.set_text("READY // LOOPBACK ONLY"); self.ai_input.set_sensitive(True); return False
        except Exception: pass
        return True
    def stop_model(self,*_):
        if getattr(self,"server",None) and self.server.poll() is None:
            self.server.terminate()
            try: self.server.wait(timeout=4)
            except subprocess.TimeoutExpired: self.server.kill()
        self.server=None
        if hasattr(self,"ai_input"): self.ai_input.set_sensitive(False)
        if hasattr(self,"ai_status"): self.ai_status.set_text("MODEL OFFLINE")
    def ask_ai(self,*_):
        prompt=self.ai_input.get_text().strip()
        if not prompt: return
        if not self.server or self.server.poll() is not None: self.msg("AI: start a local model first"); return
        self.ai_input.set_text(""); self.ai_input.set_sensitive(False)
        self.chat_messages.append({"role":"user","content":prompt}); self.save_chat("user",prompt); self.ai_write("YOU: "+prompt)
        messages=[{"role":"system","content":"You are NORTHSTAR, an offline assistant. Cite filenames when using local excerpts. Never claim internet access."}]
        excerpts=self.retrieve_local_context(prompt)
        if excerpts:
            local="\n\n".join("FILE: "+Path(path).name+"\n"+snippet for title,path,snippet in excerpts)
            messages.append({"role":"system","content":"Local library keyword search results:\n"+local})
        messages.extend(self.chat_messages[-12:])
        def work():
            try:
                payload=json.dumps({"model":"local","messages":messages,"temperature":0.7,"max_tokens":700}).encode()
                req=urllib.request.Request("http://127.0.0.1:8080/v1/chat/completions",data=payload,headers={"Content-Type":"application/json"})
                with urllib.request.urlopen(req,timeout=240) as response: data=json.load(response)
                GLib.idle_add(self.ai_received,data["choices"][0]["message"]["content"])
            except Exception as e: GLib.idle_add(self.ai_failed,str(e))
        threading.Thread(target=work,daemon=True).start()
    def ai_received(self,answer):
        self.chat_messages.append({"role":"assistant","content":answer}); self.save_chat("assistant",answer); self.ai_write("NORTHSTAR: "+answer)
        self.ai_input.set_sensitive(bool(self.server and self.server.poll() is None)); return False
    def ai_failed(self,error):
        self.ai_write("LOCAL MODEL ERROR: "+error); self.ai_input.set_sensitive(bool(self.server and self.server.poll() is None)); return False
    def add_library(self):
        p=self.page("KNOWLEDGE")
        row=Gtk.Box(spacing=8); self.search=Gtk.Entry(); self.search.set_placeholder_text("Search indexed offline documents…")
        row.pack_start(self.search,True,True,0); row.pack_start(button("SEARCH",self.search_docs),False,False,0)
        row.pack_start(button("INDEX FOLDER",self.index_folder),False,False,0); p.pack_start(row,False,False,0)
        self.results=Gtk.TextView(); self.results.set_editable(False); self.results.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        sw=Gtk.ScrolledWindow(); sw.add(self.results); p.pack_start(sw,True,True,0)
        p.pack_start(button("OPEN OFFLINE ZIM ENCYCLOPEDIA",self.open_zim),False,False,0)
        p.pack_start(Gtk.Label(label="Supported indexed sources: TXT, Markdown, CSV and PDF. ZIM encyclopedias open in the bundled Kiwix reader. All content stays local.",xalign=0,wrap=True),False,False,0)
    def index_folder(self,*_):
        dlg=Gtk.FileChooserDialog(title="Choose folder to index",parent=self,action=Gtk.FileChooserAction.SELECT_FOLDER)
        dlg.add_buttons("Cancel",Gtk.ResponseType.CANCEL,"Index",Gtk.ResponseType.OK)
        if dlg.run()==Gtk.ResponseType.OK:
            root=Path(dlg.get_filename()); count=0
            for f in root.rglob("*"):
                if f.is_file() and add_document(f): count+=1
            self.msg(f"KNOWLEDGE: indexed {count} files")
        dlg.destroy()
    def open_zim(self,*_):
        dlg=Gtk.FileChooserDialog(title="Open offline encyclopedia",parent=self,action=Gtk.FileChooserAction.OPEN)
        f=Gtk.FileFilter(); f.set_name("Kiwix ZIM archives"); f.add_pattern("*.zim"); dlg.add_filter(f)
        dlg.add_buttons("Cancel",Gtk.ResponseType.CANCEL,"Open",Gtk.ResponseType.OK)
        if dlg.run()==Gtk.ResponseType.OK:
            path=dlg.get_filename()
            try: subprocess.Popen(["kiwix-desktop",path],start_new_session=True)
            except Exception as e: self.msg("Kiwix could not open archive: "+str(e))
        dlg.destroy()
    def search_docs(self,*_):
        q=self.search.get_text().strip()
        if not q:return
        b=self.results.get_buffer(); b.set_text("")
        try:
            c=db(); rows=c.execute("SELECT title,path,snippet(docs,2,'[',']','…',18) FROM docs WHERE docs MATCH ? LIMIT 30",(q,)).fetchall(); c.close()
            out="\n".join(f"{x[0]}\n{x[1]}\n{x[2]}\n{'─'*50}" for x in rows) or "No matches in the indexed local library."
        except Exception as e: out="Search error: "+str(e)
        b.set_text(out)
    def add_maps(self):
        p=self.page("OFFLINE MAPS")
        p.pack_start(Gtk.Label(label="MBTILES LOCAL MAP VIEWER // RASTER MAPS",xalign=0),False,False,0)
        row=Gtk.Box(spacing=8); self.mapdb=Gtk.ComboBoxText()
        for f in sorted(RES.glob("maps/*.mbtiles")): self.mapdb.append_text(str(f))
        row.pack_start(self.mapdb,True,True,0)
        self.lon=Gtk.Entry(); self.lon.set_placeholder_text("Longitude"); self.lon.set_text("-120.67")
        self.lat=Gtk.Entry(); self.lat.set_placeholder_text("Latitude"); self.lat.set_text("35.49")
        self.zoom=Gtk.Entry(); self.zoom.set_placeholder_text("Zoom"); self.zoom.set_text("12")
        for w in (self.lon,self.lat,self.zoom): w.set_width_chars(9); row.pack_start(w,False,False,0)
        row.pack_start(button("SHOW MAP",self.show_tile),False,False,0); p.pack_start(row,False,False,0)
        nav=Gtk.Box(spacing=6)
        nav.pack_start(button("◀ WEST",lambda *_:self.pan_map(-1,0)),False,False,0)
        nav.pack_start(button("NORTH ▲",lambda *_:self.pan_map(0,-1)),False,False,0)
        nav.pack_start(button("SOUTH ▼",lambda *_:self.pan_map(0,1)),False,False,0)
        nav.pack_start(button("EAST ▶",lambda *_:self.pan_map(1,0)),False,False,0)
        nav.pack_start(button("ZOOM +",lambda *_:self.change_zoom(1)),False,False,0)
        nav.pack_start(button("ZOOM −",lambda *_:self.change_zoom(-1)),False,False,0)
        p.pack_start(nav,False,False,0)
        self.map_image=Gtk.Image(); frame=Gtk.Frame(); frame.add(self.map_image); p.pack_start(frame,True,True,0)
        self.map_info=Gtk.Label(label="Import raster MBTiles from USB. No online tiles are used.",xalign=0,wrap=True)
        p.pack_start(self.map_info,False,False,0)
    def change_zoom(self,delta):
        try:
            self.zoom.set_text(str(max(0,min(22,int(self.zoom.get_text())+delta))))
            self.show_tile()
        except Exception: self.map_info.set_text("Zoom must be an integer from 0 to 22.")
    def pan_map(self,dx,dy):
        try:
            lon=float(self.lon.get_text()); lat=max(-85.0511,min(85.0511,float(self.lat.get_text())))
            z=max(0,min(22,int(self.zoom.get_text()))); n=2**z
            x=int((lon+180.0)/360.0*n)
            y=int((1.0-math.asinh(math.tan(math.radians(lat)))/math.pi)/2.0*n)
            x=(x+dx)%n; y=max(0,min(n-1,y+dy))
            self.lon.set_text(str(x/n*360.0-180.0))
            self.lat.set_text(str(math.degrees(math.atan(math.sinh(math.pi*(1.0-2.0*y/n))))))
            self.show_tile()
        except Exception as e: self.map_info.set_text("Navigation failed: "+str(e))
    def show_tile(self,*_):
        path=self.mapdb.get_active_text()
        if not path: self.map_info.set_text("No local MBTiles map found. Import one from USB."); return
        try:
            lon=float(self.lon.get_text()); lat=max(-85.0511,min(85.0511,float(self.lat.get_text())))
            z=max(0,min(22,int(self.zoom.get_text()))); n=2**z
            cx=int((lon+180.0)/360.0*n)
            cy=int((1.0-math.asinh(math.tan(math.radians(lat)))/math.pi)/2.0*n)
            mosaic=GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB,False,8,768,768); mosaic.fill(0x10140fff)
            conn=sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro",uri=True); count=0
            for dy in range(-1,2):
                sy=cy+dy
                if sy<0 or sy>=n: continue
                for dx in range(-1,2):
                    sx=(cx+dx)%n
                    row=conn.execute("SELECT tile_data FROM tiles WHERE zoom_level=? AND tile_column=? AND tile_row=?",(z,sx,n-1-sy)).fetchone()
                    if row is None: row=conn.execute("SELECT tile_data FROM tiles WHERE zoom_level=? AND tile_column=? AND tile_row=?",(z,sx,sy)).fetchone()
                    if row is None: continue
                    loader=GdkPixbuf.PixbufLoader(); loader.write(row[0]); loader.close()
                    tile=loader.get_pixbuf()
                    if tile is None: continue
                    tile=tile.scale_simple(256,256,GdkPixbuf.InterpType.BILINEAR)
                    tile.copy_area(0,0,256,256,mosaic,(dx+1)*256,(dy+1)*256); count+=1
            conn.close(); self.map_image.set_from_pixbuf(mosaic)
            self.map_info.set_text("LOCAL RASTER MOSAIC // "+str(count)+"/9 tiles // zoom "+str(z)+" // "+Path(path).name)
        except Exception as e: self.map_info.set_text("Map read failed: "+str(e))
    def add_resources(self):
        p=self.page("RESOURCE BAY")
        p.pack_start(Gtk.Label(label="USB RESOURCE IMPORT / EXPORT // LOCAL FILES ONLY",xalign=0),False,False,0)
        row=Gtk.Box(spacing=8)
        row.pack_start(button("IMPORT RESOURCE BUNDLE (.nsr.zip)",self.import_bundle),False,False,0)
        row.pack_start(button("IMPORT FILES",self.import_files),False,False,0)
        row.pack_start(button("IMPORT FOLDER",self.import_folder),False,False,0)
        row.pack_start(button("EXPORT BUNDLE",self.export_resources),False,False,0)
        p.pack_start(row,False,False,0)
        self.resource_list=Gtk.TextView(); self.resource_list.set_editable(False)
        sw=Gtk.ScrolledWindow(); sw.add(self.resource_list); p.pack_start(sw,True,True,0)
        p.pack_start(Gtk.Label(label="Bundles use manifest.json and SHA-256 checksums. Imported data is never executed.",xalign=0,wrap=True),False,False,0)
        self.refresh_resources()
    def refresh_resources(self):
        lines=[]
        for f in RES.rglob("*"):
            if f.is_file(): lines.append(str(f.relative_to(RES))+"  ("+format(f.stat().st_size,",")+" bytes)")
        lines += ["MODEL  "+f.name for f in MODELS.glob("*.gguf")]
        self.resource_list.get_buffer().set_text("\n".join(lines) or "No imported resources yet.")
        self.model.remove_all()
        for f in sorted(MODELS.glob("*.gguf")): self.model.append_text(str(f))
        if len(list(MODELS.glob("*.gguf"))): self.model.set_active(0)
        self.mapdb.remove_all()
        for f in sorted(RES.glob("maps/*.mbtiles")): self.mapdb.append_text(str(f))
        if len(list(RES.glob("maps/*.mbtiles"))): self.mapdb.set_active(0)
    def import_one(self,source):
        src=Path(source)
        if src.is_symlink() or not src.is_file(): return False,"not a regular file"
        ext=src.suffix.lower()
        if ext==".gguf": dest=MODELS/src.name
        elif ext==".mbtiles": dest=RES/"maps"/src.name
        elif ext==".zim": dest=RES/"knowledge"/src.name
        elif ext in (".txt",".md",".pdf",".csv",".rst",".log"): dest=DOCS/src.name
        else: return False,"unsupported file type"
        if dest.exists(): return False,"already exists"
        dest.parent.mkdir(parents=True,exist_ok=True)
        try:
            fd,tmp_name=tempfile.mkstemp(prefix=".northstar-import-",dir=dest.parent)
            os.close(fd); tmp=Path(tmp_name)
            try:
                shutil.copy2(src,tmp)
                os.replace(tmp,dest)
            finally:
                if tmp.exists(): tmp.unlink()
        except Exception as e:
            return False,"copy failed: "+str(e)
        if dest.suffix.lower() in (".txt",".md",".pdf",".csv",".rst",".log"): add_document(dest)
        return True,str(dest)
    def show_import_errors(self,errors):
        dialog=Gtk.MessageDialog(transient_for=self,flags=0,message_type=Gtk.MessageType.INFO,buttons=Gtk.ButtonsType.OK,text="Some files were skipped")
        dialog.format_secondary_text("\n".join(errors[:25])); dialog.run(); dialog.destroy()
    def import_files(self,*_):
        dlg=Gtk.FileChooserDialog(title="Import local resource files",parent=self,action=Gtk.FileChooserAction.OPEN)
        dlg.set_select_multiple(True); dlg.add_buttons("Cancel",Gtk.ResponseType.CANCEL,"Import",Gtk.ResponseType.OK)
        if dlg.run()==Gtk.ResponseType.OK:
            count=0; errors=[]
            for src in dlg.get_filenames():
                ok,detail=self.import_one(src)
                if ok: count+=1
                elif detail!="unsupported file type": errors.append(Path(src).name+": "+detail)
            self.msg("RESOURCE BAY: imported "+str(count)+"; skipped "+str(len(errors)))
            if errors: self.show_import_errors(errors)
            self.refresh_resources()
        dlg.destroy()
    def import_folder(self,*_):
        dlg=Gtk.FileChooserDialog(title="Import folder from USB",parent=self,action=Gtk.FileChooserAction.SELECT_FOLDER)
        dlg.add_buttons("Cancel",Gtk.ResponseType.CANCEL,"Import folder",Gtk.ResponseType.OK)
        if dlg.run()==Gtk.ResponseType.OK:
            root=Path(dlg.get_filename()); count=0; errors=[]
            for current,dirs,files in os.walk(root,followlinks=False):
                dirs[:]=[name for name in dirs if not (Path(current)/name).is_symlink()]
                for name in files:
                    ok,detail=self.import_one(Path(current)/name)
                    if ok: count+=1
                    elif detail!="unsupported file type": errors.append(name+": "+detail)
            self.msg("RESOURCE BAY: imported "+str(count)+"; skipped "+str(len(errors)))
            if errors: self.show_import_errors(errors)
            self.refresh_resources()
        dlg.destroy()
    def export_resources(self,*_):
        dlg=Gtk.FileChooserDialog(title="Export NORTHSTAR resource bundle",parent=self,action=Gtk.FileChooserAction.SAVE)
        dlg.set_current_name("northstar-resources.nsr.zip")
        dlg.add_buttons("Cancel",Gtk.ResponseType.CANCEL,"Export",Gtk.ResponseType.ACCEPT)
        if dlg.run()!=Gtk.ResponseType.ACCEPT: dlg.destroy(); return
        output=Path(dlg.get_filename()); dlg.destroy()
        if output.suffix.lower()!=".zip": output=output.with_suffix(".nsr.zip")
        try:
            entries=[]
            with zipfile.ZipFile(output,"w",compression=zipfile.ZIP_STORED,allowZip64=True) as archive:
                sources=[]
                sources.extend(("models/"+f.name,f) for f in MODELS.glob("*.gguf") if f.is_file() and not f.is_symlink())
                sources.extend(("resources/"+str(f.relative_to(RES)),f) for f in RES.rglob("*") if f.is_file() and not f.is_symlink())
                sources.extend(("documents/"+str(f.relative_to(DOCS)),f) for f in DOCS.rglob("*") if f.is_file() and not f.is_symlink())
                for arc,source in sources:
                    digest=hashlib.sha256()
                    with source.open("rb") as stream:
                        for chunk in iter(lambda:stream.read(1024*1024),b""): digest.update(chunk)
                    archive.write(source,arc)
                    entries.append({"path":arc,"sha256":digest.hexdigest()})
                archive.writestr("manifest.json",json.dumps({"schema":1,"category":"other","files":entries},indent=2))
            self.msg("RESOURCE BAY: exported "+str(len(entries))+" files to "+output.name)
        except Exception as e: self.msg("EXPORT FAILED: "+str(e))
    def import_bundle(self,*_):
        dlg=Gtk.FileChooserDialog(title="Select NORTHSTAR bundle",parent=self,action=Gtk.FileChooserAction.OPEN)
        dlg.add_filter(self.zip_filter()); dlg.add_buttons("Cancel",Gtk.ResponseType.CANCEL,"Verify and import",Gtk.ResponseType.OK)
        if dlg.run()!=Gtk.ResponseType.OK: dlg.destroy(); return
        archive=Path(dlg.get_filename()); dlg.destroy()
        try:
            with zipfile.ZipFile(archive) as z:
                names=z.namelist()
                if len(names)!=len(set(names)): raise ValueError("Duplicate ZIP member names are not allowed")
                if "manifest.json" not in names: raise ValueError("manifest.json missing")
                if z.getinfo("manifest.json").file_size>1024*1024: raise ValueError("Manifest exceeds 1 MiB")
                manifest=json.loads(z.read("manifest.json"))
                if manifest.get("schema")!=1: raise ValueError("Unsupported bundle schema")
                category=manifest.get("category","documents")
                if category not in ("models","maps","knowledge","documents","other"): raise ValueError("Invalid category")
                entries=manifest.get("files",[])
                if not entries: raise ValueError("Bundle contains no file entries")
                with tempfile.TemporaryDirectory(dir=DATA) as td:
                    stage=Path(td)
                    free_at_start=shutil.disk_usage(stage).free
                    seen=set(); total=0
                    for entry in entries:
                        rel=Path(entry["path"])
                        if rel.is_absolute() or ".." in rel.parts or str(rel) not in names or str(rel) in seen: raise ValueError("Unsafe, duplicate or missing archive path")
                        seen.add(str(rel))
                        info=z.getinfo(str(rel)); total+=info.file_size
                        if stat.S_ISLNK(info.external_attr >> 16): raise ValueError("Symbolic links are not allowed in resource bundles")
                        if total > 100*1024*1024*1024: raise ValueError("Bundle exceeds 100 GiB safety limit")
                        if total > max(0,free_at_start-256*1024*1024): raise ValueError("Bundle is larger than available disk space; keep at least 256 MiB free")
                        target=stage/rel; target.parent.mkdir(parents=True,exist_ok=True)
                        digest=hashlib.sha256()
                        with z.open(info) as src, target.open("wb") as dst:
                            while True:
                                chunk=src.read(1024*1024)
                                if not chunk: break
                                digest.update(chunk); dst.write(chunk)
                        if digest.hexdigest().lower()!=entry["sha256"].lower(): raise ValueError("SHA-256 mismatch: "+str(rel))
                    planned=[]; destinations=set()
                    for entry in entries:
                        rel=Path(entry["path"]); target=stage/rel
                        suffix=target.suffix.lower()
                        prefix=rel.parts[0].lower() if rel.parts else ""
                        if (category=="models" or prefix=="models") and suffix==".gguf":
                            dest=MODELS
                        elif (category=="maps" or prefix=="maps" or prefix=="resources" and len(rel.parts)>1 and rel.parts[1]=="maps") and suffix==".mbtiles":
                            dest=RES/"maps"
                        elif suffix==".zim":
                            dest=RES/"knowledge"
                        elif category in ("knowledge","documents") or prefix=="documents" or suffix in (".txt",".md",".pdf",".csv",".rst",".log"):
                            dest=DOCS
                        else:
                            dest=RES/"other"
                        dest.mkdir(parents=True,exist_ok=True)
                        final=dest/rel.name
                        key=str(final.resolve())
                        if key in destinations: raise ValueError("Multiple entries target the same destination: "+final.name)
                        destinations.add(key)
                        if final.exists(): raise ValueError("Import would overwrite existing resource: "+final.name)
                        planned.append((target,final))
                    for target,final in planned:
                        shutil.copy2(target,final)
                        if final.suffix.lower() in (".txt",".md",".pdf",".csv",".rst",".log"): add_document(final)
            self.msg(f"Verified and imported {len(entries)} file(s) from {archive.name}")
            self.refresh_resources()
        except Exception as e: self.msg("IMPORT REJECTED: "+str(e))
    def zip_filter(self):
        f=Gtk.FileFilter(); f.set_name("NORTHSTAR ZIP bundles"); f.add_pattern("*.zip"); f.add_pattern("*.nsr.zip"); return f

def main():
    w=Northstar(); w.connect("destroy",lambda *_:(w.stop_model(),Gtk.main_quit()))
    w.show_all()
    if "--smoke-test" in sys.argv: GLib.timeout_add(800,Gtk.main_quit)
    Gtk.main()
if __name__=="__main__": main()
