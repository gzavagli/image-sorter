import os
import io
import random
import shutil
import math
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import rawpy
from PIL import Image

app = FastAPI()

# Mount static folder
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def root():
    return RedirectResponse(url="/static/index.html")

# State
state = {
    "images": {}, # map from img_id to { id, filename, full_path, rating, matches }
    "current_path": None,
}

class Vote(BaseModel):
    winner_id: str
    loser_id: str

@app.get("/api/images")
async def load_images(path: str):
    if not os.path.isdir(path):
        raise HTTPException(status_code=400, detail="Invalid directory path")
    
    supported_extensions = {".jpg", ".jpeg", ".nef", ".neff"}
    groups = {}
    for filename in os.listdir(path):
        if filename.startswith("._"): continue # skip hidden files
        ext = os.path.splitext(filename)[1].lower()
        if ext in supported_extensions:
            base_name = os.path.splitext(filename)[0]
            if base_name not in groups:
                groups[base_name] = []
            groups[base_name].append(filename)
            
    images = {}
    for base_name, files in groups.items():
        img_id = str(len(images))
        # Prefer JPEG for the primary preview if a sidecar pair exists
        primary_file = files[0]
        for f in files:
            if os.path.splitext(f)[1].lower() in {".jpg", ".jpeg"}:
                primary_file = f
                break
                
        images[img_id] = {
            "id": img_id,
            "filename": primary_file,
            "full_path": os.path.join(path, primary_file),
            "all_paths": [os.path.join(path, f) for f in files],
            "rating": 1400,
            "matches": 0
        }
            
    state["images"] = images
    state["current_path"] = path
    
    return {"count": len(images)}

@app.get("/api/next-pair")
async def get_next_pair():
    images = list(state["images"].values())
    if len(images) < 2:
        raise HTTPException(status_code=400, detail="Not enough images")
    
    # Pick two images. First, find one with the lowest matches
    images.sort(key=lambda x: (x["matches"], random.random()))
    img1 = images[0]
    
    others = [img for img in images if img["id"] != img1["id"]]
    # Match with someone of similar rating
    others.sort(key=lambda x: abs(x["rating"] - img1["rating"]) + random.randint(0, 50))
    img2 = others[0]
    
    # Randomize the order so the winner isn't always on the left/right
    pair = [img1, img2]
    random.shuffle(pair)
    
    return {"pair": pair}

@app.post("/api/vote")
async def vote(vote: Vote):
    if vote.winner_id not in state["images"] or vote.loser_id not in state["images"]:
        raise HTTPException(status_code=400, detail="Invalid image IDs")
        
    winner = state["images"][vote.winner_id]
    loser = state["images"][vote.loser_id]
    
    K = 32
    expected_winner = 1 / (1 + math.pow(10, (loser["rating"] - winner["rating"]) / 400))
    expected_loser = 1 / (1 + math.pow(10, (winner["rating"] - loser["rating"]) / 400))
    
    winner["rating"] += K * (1 - expected_winner)
    loser["rating"] += K * (0 - expected_loser)
    
    winner["matches"] += 1
    loser["matches"] += 1
    
    return {"status": "ok"}

@app.get("/api/ranking")
async def get_ranking():
    images = list(state["images"].values())
    images.sort(key=lambda x: x["rating"], reverse=True)
    return {"ranking": images}

@app.post("/api/complete")
async def complete_sorting():
    images = list(state["images"].values())
    if not images:
        raise HTTPException(status_code=400, detail="No images to sort")
        
    images.sort(key=lambda x: x["rating"], reverse=True)
    
    base_folder = state["current_path"]
    if not base_folder:
        raise HTTPException(status_code=400, detail="No current directory set")
        
    # Find next available ranked folder name
    target_dir_name = "ranked"
    target_dir_path = os.path.join(base_folder, target_dir_name)
    counter = 1
    
    while os.path.exists(target_dir_path):
        target_dir_name = f"ranked{counter}"
        target_dir_path = os.path.join(base_folder, target_dir_name)
        counter += 1
        
    # Create the new folder
    os.makedirs(target_dir_path)
    
    pad_len = len(str(len(images)))
    rank = 1
    for img in images:
        for old_path in img.get("all_paths", [img["full_path"]]):
            filename = os.path.basename(old_path)
            
            new_filename = f"{str(rank).zfill(pad_len)}_{filename}"
            new_path = os.path.join(target_dir_path, new_filename)
            
            # Copy the file instead of moving/renaming, preserving metadata
            shutil.copy2(old_path, new_path)
            
        rank += 1
        
    return {"status": "ok", "message": f"Copied {len(images)} files to '{target_dir_name}' directory."}

@app.get("/preview/{image_id}")
def get_preview(image_id: str):
    if image_id not in state["images"]:
        raise HTTPException(status_code=404, detail="Image not found")
        
    image_info = state["images"][image_id]
    path = image_info["full_path"]
    ext = os.path.splitext(path)[1].lower()
    
    if ext in {".nef", ".neff"}:
        try:
            with rawpy.imread(path) as raw:
                try:
                    thumb = raw.extract_thumb()
                    if thumb.format == rawpy.ThumbFormat.JPEG:
                        return Response(content=thumb.data, media_type="image/jpeg")
                    else:
                        rgb = raw.postprocess(half_size=True)
                        img = Image.fromarray(rgb)
                        buf = io.BytesIO()
                        img.save(buf, format="JPEG")
                        return Response(content=buf.getvalue(), media_type="image/jpeg")
                except rawpy.LibRawNoThumbnailError:
                    rgb = raw.postprocess(half_size=True)
                    img = Image.fromarray(rgb)
                    buf = io.BytesIO()
                    img.save(buf, format="JPEG")
                    return Response(content=buf.getvalue(), media_type="image/jpeg", headers={"Cache-Control": "max-age=86400"})
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    else:
        try:
            with open(path, "rb") as f:
                return Response(content=f.read(), media_type="image/jpeg", headers={"Cache-Control": "max-age=86400"})
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
