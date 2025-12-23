import os, sys, re, shutil

def dirScan(dir, suffix):
    rec = []
    for root, dirs, files in os.walk(dir):
        for filename in files:
            name, suf = os.path.splitext(filename)
            if suf == suffix:
                name = root+"/"+filename
                rec.append(name.replace("\\", "/").replace("//", "/"))
    return rec

img_list = {}
for term in dirScan("image", ".png"):
    img_list[term.replace("image/3d/", "").replace(".png", "")] = 0

if os.path.exists("data/3d"):
    rec = shutil.rmtree("data/3d")

rec = shutil.copytree("image/3d", "data/3d")
with open("texture_info.csv", "r") as f:
    for line in f:
        info = line.strip().split(",")
        if info[0] in img_list:
            rec = shutil.copyfile("origin/3d/"+info[0]+".ntfp_", "data/3d/"+info[0]+".ntfp_")
            rec = shutil.copyfile("origin/3d/"+info[0]+".ntft_", "data/3d/"+info[0]+".ntft_")
            info[0] = "data/3d/"+info[0]
            res = os.system("yyt2_ntft in "+info[0]+".png "+info[0]+".ntft_ "+info[0]+".ntfp_ "+str(8*pow(2, int(info[2]))))
            res = os.system("lzss -evn "+info[0]+".ntft_ "+info[0]+".ntfp_")
            os.remove(info[0]+".png")

find = True
while find:
    find = False
    for root, dirs, files in os.walk("data"):
        if len(files) + len(dirs) == 0:
            rec = shutil.rmtree(root, onerror=remove_readonly)
            find = True
        for filename in files:
            name, suf = os.path.splitext(filename)
            if suf != ".ntfp_" and suf != ".ntft_":
                name = root+"/"+filename
                os.remove(name.replace("\\", "/").replace("//", "/"))
                find = True

