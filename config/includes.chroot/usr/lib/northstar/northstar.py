#!/usr/bin/python3
import os, sys, json, sqlite3, hashlib, zipfile, shutil, tempfile, subprocess, urllib.request, urllib.error, math, csv, stat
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
        self.status.set_border_width(8); outer.pack_end(self.status,False,False,0)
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
        if self.model.get_model() and len(list(MODELS.glob("*.gguf"))): self.model.set_active(0)
        row.pack_start(self.model,True,True,0)
        row.pack_start(button("START MODEL",self.start_model),False,False,0)
        row.pack_start(button("STOP",self.stop_model),False,False,0)
        self.ai_log=Gtk.TextView(); self.ai_log.set_editable(False); self.ai_log.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        sw=Gtk.ScrolledWindow(); sw.add(self.ai_log); p.pack_start(sw,True,True,0)
        inp=Gtk.Box(spacing=8); self.ai_input=Gtk.Entry(); self.ai_input.set_placeholder_text("Ask your local model…")
        inp.pack_start(self.ai_input,True,True,0); inp.pack_start(button("SEND",self.ask_ai),False,False,0); p.pack_start(inp,False,False,0)
        self.server=None
        p.pack_start(Gtk.Label(label="Requires a compatible local llama-server binary and an imported GGUF model. No cloud fallback.",xalign=0,wrap=True),False,False,0)
    def ai_write(self,s):
        b=self.ai_log.get_buffer(); b.insert(b.get_end_iter(),s+"\n\n")
    def start_model(self,*_):
        model=self.model.get_active_text()
        if not model or not Path(model).exists(): self.msg("AI: import a .gguf model in RESOURCE BAY first"); return
        binary=shutil.which("llama-server") or shutil.which("llama.cpp-server")
        if not binary: self.msg("AI: llama-server binary not installed; add it locally from a trusted USB package"); return
        self.stop_model()
        try:
            self.server=subprocess.Popen([binary,"-m",model,"--host","127.0.0.1","--port","8080","-c","4096"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            self.msg("AI: local model server starting on loopback")
        except Exception as e: self.msg("AI start failed: "+str(e))
    def stop_model(self,*_):
        if self.server and self.server.poll() is None: self.server.terminate()
        self.server=None
    def ask_ai(self,*_):
        prompt=self.ai_input.get_text().strip()
        if not prompt:return
        self.ai_input.set_text("")
        self.ai_write("YOU: "+prompt)
        def work():
            try:
                payload=json.dumps({"model":"local","messages":[{"role":"user","content":prompt}],"temperature":0.7,"max_tokens":700}).encode()
                req=urllib.request.Request("http://127.0.0.1:8080/v1/chat/completions",data=payload,headers={"Content-Type":"application/json"})
                with urllib.request.urlopen(req,timeout=180) as r: data=json.load(r)
                answer=data["choices"][0]["message"]["content"]
                GLib.idle_add(self.ai_write,"NORTHSTAR: "+answer)
            except Exception as e: GLib.idle_add(self.ai_write,"LOCAL MODEL UNAVAILABLE: "+str(e))
        import threading; threading.Thread(target=work,daemon=True).start()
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
            try: subprocess.Popen(["kiwix",path],start_new_session=True)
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
        p.pack_start(Gtk.Label(label="MBTILES LOCAL MAP VIEWER",xalign=0),False,False,0)
        row=Gtk.Box(spacing=8); self.mapdb=Gtk.ComboBoxText()
        for f in sorted(RES.glob("maps/*.mbtiles")): self.mapdb.append_text(str(f))
        row.pack_start(self.mapdb,True,True,0)
        self.lon=Gtk.Entry(); self.lon.set_placeholder_text("Longitude"); self.lon.set_text("-120.67")
        self.lat=Gtk.Entry(); self.lat.set_placeholder_text("Latitude"); self.lat.set_text("35.49")
        self.zoom=Gtk.Entry(); self.zoom.set_placeholder_text("Zoom"); self.zoom.set_text("12")
        for w in (self.lon,self.lat,self.zoom): w.set_width_chars(9); row.pack_start(w,False,False,0)
        row.pack_start(button("SHOW TILE",self.show_tile),False,False,0); p.pack_start(row,False,False,0)
        self.map_image=Gtk.Image(); frame=Gtk.Frame(); frame.add(self.map_image); p.pack_start(frame,True,True,0)
        self.map_info=Gtk.Label(label="Import a raster MBTiles database in RESOURCE BAY. No online map tiles are used.",xalign=0,wrap=True); p.pack_start(self.map_info,False,False,0)
    def show_tile(self,*_):
        path=self.mapdb.get_active_text()
        if not path: self.map_info.set_text("No local MBTiles map found. Import one from USB."); return
        try:
            lon=float(self.lon.get_text()); lat=float(self.lat.get_text()); z=max(0,min(22,int(self.zoom.get_text())))
            lat=max(-85.0511,min(85.0511,lat)); n=2**z
            x=int((lon+180)/360*n); y=int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n)
            c=sqlite3.connect(path)
            row=c.execute("SELECT tile_data FROM tiles WHERE zoom_level=? AND tile_column=? AND tile_row=?",(z,x,n-1-y)).fetchone()
            if not row: row=c.execute("SELECT tile_data FROM tiles WHERE zoom_level=? AND tile_column=? AND tile_row=?",(z,x,y)).fetchone()
            c.close()
            if not row: self.map_info.set_text("This MBTiles pack has no tile at this coordinate and zoom."); return
            loader=GdkPixbuf.PixbufLoader(); loader.write(row[0]); loader.close(); self.map_image.set_from_pixbuf(loader.get_pixbuf())
            self.map_info.set_text(f"LOCAL TILE • z{z} x{x} y{y} • {Path(path).name}")
        except Exception as e: self.map_info.set_text("Map read failed: "+str(e))
    def add_resources(self):
        p=self.page("RESOURCE BAY")
        p.pack_start(Gtk.Label(label="USB RESOURCE IMPORT  //  LOCAL FILES ONLY",xalign=0),False,False,0)
        row=Gtk.Box(spacing=8); row.pack_start(button("IMPORT RESOURCE BUNDLE (.nsr.zip)",self.import_bundle),False,False,0); row.pack_start(button("IMPORT FILES / FOLDER",self.import_files),False,False,0); p.pack_start(row,False,False,0)
        self.resource_list=Gtk.TextView(); self.resource_list.set_editable(False); sw=Gtk.ScrolledWindow(); sw.add(self.resource_list); p.pack_start(sw,True,True,0)
        p.pack_start(Gtk.Label(label="Bundle format: manifest.json with schema=1, category, and files[] entries containing path + sha256. Archives are path-traversal checked and checksummed before activation.",xalign=0,wrap=True),False,False,0)
        self.refresh_resources()
    def refresh_resources(self):
        lines=[]
        for f in RES.rglob("*"):
            if f.is_file(): lines.append(f"{f.relative_to(RES)}  ({f.stat().st_size:,} bytes)")
        lines += [f"MODEL  {f.name}" for f in MODELS.glob("*.gguf")]
        self.resource_list.get_buffer().set_text("\n".join(lines) or "No imported resources yet.")
        self.model.remove_all()
        for f in sorted(MODELS.glob("*.gguf")): self.model.append_text(str(f))
        if self.model.get_model() and len(list(MODELS.glob("*.gguf"))): self.model.set_active(0)
        self.mapdb.remove_all()
        for f in sorted(RES.glob("maps/*.mbtiles")): self.mapdb.append_text(str(f))
        if self.mapdb.get_model() and len(list(RES.glob("maps/*.mbtiles"))): self.mapdb.set_active(0)
    def import_files(self,*_):
        dlg=Gtk.FileChooserDialog(title="Import local resource files",parent=self,action=Gtk.FileChooserAction.OPEN)
        dlg.set_select_multiple(True); dlg.add_buttons("Cancel",Gtk.ResponseType.CANCEL,"Import",Gtk.ResponseType.OK)
        if dlg.run()==Gtk.ResponseType.OK:
            count=0
            for src in dlg.get_filenames():
                f=Path(src); dest=MODELS/f.name if f.suffix.lower()==".gguf" else RES/("maps" if f.suffix.lower()==".mbtiles" else "knowledge" if f.suffix.lower()==".zim" else "documents")/f.name
                dest.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(f,dest)
                if dest.suffix.lower() in (".txt",".md",".pdf",".csv"): add_document(dest)
                count+=1
            self.msg(f"RESOURCE BAY: imported {count} file(s)"); self.refresh_resources()
        dlg.destroy()
    def import_bundle(self,*_):
        dlg=Gtk.FileChooserDialog(title="Select NORTHSTAR bundle",parent=self,action=Gtk.FileChooserAction.OPEN)
        dlg.add_filter(self.zip_filter()); dlg.add_buttons("Cancel",Gtk.ResponseType.CANCEL,"Verify and import",Gtk.ResponseType.OK)
        if dlg.run()!=Gtk.ResponseType.OK: dlg.destroy(); return
        archive=Path(dlg.get_filename()); dlg.destroy()
        try:
            with zipfile.ZipFile(archive) as z:
                names=z.namelist()
                if "manifest.json" not in names: raise ValueError("manifest.json missing")
                manifest=json.loads(z.read("manifest.json"))
                if manifest.get("schema")!=1: raise ValueError("Unsupported bundle schema")
                category=manifest.get("category","documents")
                if category not in ("models","maps","knowledge","documents","other"): raise ValueError("Invalid category")
                entries=manifest.get("files",[])
                if not entries: raise ValueError("Bundle contains no file entries")
                with tempfile.TemporaryDirectory(dir=DATA) as td:
                    stage=Path(td)
                    seen=set(); total=0
                    for entry in entries:
                        rel=Path(entry["path"])
                        if rel.is_absolute() or ".." in rel.parts or str(rel) not in names or str(rel) in seen: raise ValueError("Unsafe, duplicate or missing archive path")
                        seen.add(str(rel))
                        info=z.getinfo(str(rel)); total+=info.file_size
                        if stat.S_ISLNK(info.external_attr >> 16): raise ValueError("Symbolic links are not allowed in resource bundles")
                        if total > 100*1024*1024*1024: raise ValueError("Bundle exceeds 100 GiB safety limit")
                        target=stage/rel; target.parent.mkdir(parents=True,exist_ok=True)
                        digest=hashlib.sha256()
                        with z.open(info) as src, target.open("wb") as dst:
                            while True:
                                chunk=src.read(1024*1024)
                                if not chunk: break
                                digest.update(chunk); dst.write(chunk)
                        if digest.hexdigest().lower()!=entry["sha256"].lower(): raise ValueError("SHA-256 mismatch: "+str(rel))
                    planned=[]
                    for entry in entries:
                        rel=Path(entry["path"]); target=stage/rel
                        suffix=target.suffix.lower()
                        if category=="models" and suffix==".gguf":
                            dest=MODELS
                        elif category=="maps" and suffix==".mbtiles":
                            dest=RES/"maps"
                        elif suffix==".zim":
                            dest=RES/"knowledge"
                        elif category in ("knowledge","documents") or suffix in (".txt",".md",".pdf",".csv",".rst",".log"):
                            dest=DOCS
                        else:
                            dest=RES/category
                        dest.mkdir(parents=True,exist_ok=True)
                        final=dest/rel.name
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
    w.show_all(); Gtk.main()
if __name__=="__main__": main()
