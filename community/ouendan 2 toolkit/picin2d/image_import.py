import os, sys, re, shutil, stat

def remove_readonly(func, path, _):
    os.chmod(path, stat.S_IWRITE)
    func(path)

def dirScan(dir, suffix):
    rec = []
    for root, dirs, files in os.walk(dir):
        for filename in files:
            name, suf = os.path.splitext(filename)
            if suf == suffix:
                name = root+"/"+filename
                rec.append(name.replace("\\", "/").replace("//", "/"))
    return rec

def dirCopy(src, dst):
    for root, dirs, files in os.walk(src):
        for filename in files:
            if not os.path.exists(os.path.join(dst, filename)):
                rec = shutil.copyfile(os.path.join(src, filename), os.path.join(dst, filename))

def fdCopy(src, dst):
    if not os.path.exists(src):
        return
    dst_dir, dst_filename = os.path.split(dst)
    if not os.path.exists(dst_dir):
        os.makedirs(dst_dir)
    rec = shutil.copyfile(src, dst)

if os.path.exists("data/2d"):
    rec = shutil.rmtree("data/2d", onerror=remove_readonly)

rec = shutil.copytree("image/2d", "data/2d")
with open("bitmap_info.csv", "r") as f:
    for line in f:
        info = line.strip().split(",")
        if info[1] == "NCLR":
            continue
        name, suf = os.path.splitext(info[0])
        if suf == ".NSCR_":
            file_img = "data/2d/"+name+".bmp"
            if os.path.exists(file_img):
                file_map = "data/2d/"+info[0]
                if os.path.exists("origin/2d/"+info[0]):
                    rec = fdCopy("origin/2d/"+info[0], file_map)
                else:
                    print("Error: 2d/"+info[0]+" is not exist!")
                    continue
                file_pal = "data/2d/"+info[1]+".NCLR_"
                if os.path.exists("origin/2d/"+info[1]+".NCLR_"):
                    rec = fdCopy("origin/2d/"+info[1]+".NCLR_", file_pal)
                else:
                    print("Error: 2d/"+info[1]+".NCLR_"+" is not exist!")
                    os.remove(file_map)
                    continue
                file_tile = "data/2d/"+info[2]+".NCGR_"
                mode = "0"
                if not os.path.exists(file_tile):
                    if os.path.exists("origin/2d/"+info[2]+".NCGR_"):
                        rec = fdCopy("origin/2d/"+info[2]+".NCGR_", file_tile)
                    else:
                        print("Error: 2d/"+info[2]+".NCGR_"+" is not exist!")
                        os.remove(file_map)
                        os.remove(file_pal)
                        continue
                else:
                    rec = os.system(" ".join(["lzss -d", file_tile]))
                    mode = "-1"
                rec = os.system(" ".join(["yyt2_nscr in", file_img, file_map, file_tile, file_pal, mode]))
                rec = os.system(" ".join(["lzss -evn", file_map, file_tile, file_pal]))
                os.remove(file_img)
        elif suf == ".NCER_":
            file_img = "data/2d/"+name
            if os.path.exists(file_img):
                file_map = "data/2d/"+info[0]
                if os.path.exists("origin/2d/"+info[0]):
                    rec = fdCopy("origin/2d/"+info[0], file_map)
                else:
                    print("Error: 2d/"+info[0]+" is not exist!")
                    continue
                file_pal = "data/2d/"+info[1]+".NCLR_"
                if os.path.exists("origin/2d/"+info[1]+".NCLR_"):
                    rec = fdCopy("origin/2d/"+info[1]+".NCLR_", file_pal)
                else:
                    print("Error: 2d/"+info[1]+".NCLR_"+" is not exist!")
                    os.remove(file_map)
                    continue
                file_tile = "data/2d/"+info[2]+".NCGR_"
                file_tile_ref = "origin/2d/"+info[2]+".NCGR_"
                mode = "0"
                if not os.path.exists(file_tile):
                    if os.path.exists(file_tile_ref):
                        rec = fdCopy(file_tile_ref, file_tile)
                    else:
                        print("Error: 2d/"+info[2]+".NCGR_"+" is not exist!")
                        os.remove(file_map)
                        os.remove(file_pal)
                        continue
                else:
                    rec = os.system(" ".join(["lzss -d", file_tile]))
                    mode = "-1"
                rec = os.system(" ".join(["yyt2_ncer in", file_img, file_map, file_tile, file_tile_ref, file_pal, mode]))
                rec = os.system(" ".join(["lzss -evn", file_map, file_tile, file_pal]))
                rec = shutil.rmtree(file_img, onerror=remove_readonly)

find = True
while find:
    find = False
    for root, dirs, files in os.walk("data"):
        if len(files) + len(dirs) == 0:
            rec = shutil.rmtree(root, onerror=remove_readonly)
            find = True
        for filename in files:
            name, suf = os.path.splitext(filename)
            if suf == ".bmp" or suf == ".png" or suf == ".dat":
                name = root+"/"+filename
                os.remove(name.replace("\\", "/").replace("//", "/"))
                find = True

