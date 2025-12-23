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

if os.path.exists("data/2d"):
    rec = shutil.rmtree("data/2d", onerror=remove_readonly)

rec = shutil.copytree("image/2d", "data/2d")
with open("bitmap_filter.csv", "r") as f:
    for line in f:
        info = line.strip().split(",")
        name, suf = os.path.splitext(info[0])
        if suf == ".NSCR_":
            if os.path.exists("image/2d/"+name+".bmp"):
                rec = shutil.copyfile("origin/2d/"+info[0], "data/2d/"+info[0])
                rec = shutil.copyfile("origin/2d/"+info[1]+".NCLR_", "data/2d/"+info[1]+".NCLR_")
                rec = shutil.copyfile("origin/2d/"+info[2]+".NCGR_", "data/2d/"+info[2]+".NCGR_")
                res = os.system("yyt2_nscr in data/2d/"+name+".bmp data/2d/"+info[0]+" data/2d/"+info[2]+".NCGR_ data/2d/"+info[1]+".NCLR_")
                res = os.system("lzss -evn data/2d/"+info[0]+" data/2d/"+info[2]+".NCGR_ data/2d/"+info[1]+".NCLR_")
                os.remove("data/2d/"+name+".bmp")
        elif suf == ".NCER_":
            if os.path.exists("image/2d/"+name):
                (pathname, extension) = os.path.splitext(info[0])
                rec = dirCopy("origin/2d/"+name, "data/2d/"+name)
                rec = shutil.copyfile("origin/2d/"+info[0], "data/2d/"+info[0])
                rec = shutil.copyfile("origin/2d/"+info[1]+".NCLR_", "data/2d/"+info[1]+".NCLR_")
                rec = shutil.copyfile("origin/2d/"+info[2]+".NCGR_", "data/2d/"+info[2]+".NCGR_")
                res = os.system("yyt2_ncer in data/2d/"+pathname+" data/2d/"+info[0]+" data/2d/"+info[2]+".NCGR_ data/2d/"+info[1]+".NCLR_")
                res = os.system("lzss -evn data/2d/"+info[0]+" data/2d/"+info[2]+".NCGR_ data/2d/"+info[1]+".NCLR_")
                rec = shutil.rmtree("data/2d/"+name, onerror=remove_readonly)

find = True
while find:
    find = False
    for root, dirs, files in os.walk("data"):
        if len(files) + len(dirs) == 0:
            os.rmdir(root)
            find = True
        for filename in files:
            name, suf = os.path.splitext(filename)
            if suf == ".bmp" or suf == ".png":
                name = root+"/"+filename
                os.remove(name.replace("\\", "/").replace("//", "/"))
                find = True



