#!/usr/bin/env python3
"""
Tomb Raider starring Lara Croft (Nokia N-Gage, v1.0 retail) - Outfit option
by RazvanG - https://github.com/razvang-dev

Adds "Outfit : AoD / Classic" to the game's Options menu.
Needs Python 3.8 or newer and your own dump of the game. Nothing else to install.

  python add_outfit_option.py DUMP [-o OUTPUT.zip]

DUMP is a .zip or a folder. It is only read, never changed.
"""
import argparse,hashlib,os,struct,sys,time,zipfile,zlib

DIR='system/apps/tombraider/'
FILES={
    'tombraider.app':dict(          # front end: the menu
        file='767d2a2ab90d50cd88fec42574750d40cb2f6fce5548378acd8732e3cfb3a9a5',
        image='18bc7e2a70dd24ba0adc9673793095cf174602aa5272f8d1a31320d6feb2f4b5',
        base=0x10001000,cave=0x10029e84,patches=[     # address, retail instruction, new instruction
        (0x10009174, 0xeb0041b0, 0xeb008343),
        (0x1000ba48, 0x0a000016, 0x0a007936),
        (0x10011f84, 0xebfffe6a, 0xeb005fd6),
        ],code=bytes.fromhex('''
0000000070402de90040a0e169beffeb0400a0e1dbd3ffeb015040e2040055e30050a0835c608fe2016c86e2056386e00562
86e0000094e5a50e80e20610a0e132dfffeb000094e5a60e80e2281086e22edfffeb0400a0e17040bde81eff2fe110402de9
919effeb1e0000eba54080e22c00a0e3b3e2ffeb000050e30600000a0410a0e1b4208fe2022c82e2c0ddffeb0010a0e10500
a0e1849effeb1040bde81eff2fe150009de554209de5002042e0060052e3da86ff1a80108fe2021c81e2d0e6ffeb000050e3
d586ff1a050000eb010020e2140000eb109effeb0130a0e30530c0e5ce86ffea30402de924008fe2020c80e24c108fe2021c
81e27de6ffeb0050a0e30040b0e10400000ad9e6ffeb010050e30150a0030400a0e189e6ffeb0500a0e13040bde81eff2fe1
10402de904d04de200008de5d8008fe2010c80e2a78cffebcc008fe2010c80e2f8108fe2011c81e267e6ffeb0040b0e10600
000a0d00a0e10410a0e30120a0e30430a0e190e6ffeb0400a0e172e6ffeb04d08de21040bde81eff2fe14f00750074006600
6900740020003a00200041006f004400000000000000000000000000000000004f007500740066006900740020003a002000
43006c00610073007300690063000000000000000000540065006e007500650020003a00200041006f004400000000000000
000000000000000000000000540065006e007500650020003a00200043006c00610073007300690071007500650000000000
00004f007500740066006900740020003a00200041006f004400000000000000000000000000000000004f00750074006600
6900740020003a0020004b006c006100730073006900730063006800000000005400720061006a00650020003a0020004100
6f0044000000000000000000000000000000000000005400720061006a00650020003a00200043006c00e100730069006300
6f000000000000000000000043006f007300740075006d00650020003a00200041006f004400000000000000000000000000
000043006f007300740075006d00650020003a00200043006c00610073007300690063006f0000000000633a5c7379737465
6d5c617070735c746f6d627261696465725c6f75746669742e646174000000006f757466697400007262000077620000
''')),
    'tombraider.nax':dict(          # engine: loads the outfit
        file='c5104ef10e04776c055a9a72571a6190e314416b0c96f4d873571178766c60c0',
        image='aeb4ed67f723a7c1e2dac1c3205d6b0e8b3bb94554d304b9d1aed44948c91c4e',
        base=0x401000,cave=0x45ef00,patches=[
        (0x4025c4, 0xeb00727f, 0xeb01724d),
        ],code=bytes.fromhex('''
07402de908d04de20030a0e300308de550008fe2000080e270108fe2001081e2bef1ffeb000050e30700000a04008de50030
a0e10d00a0e10110a0e30120a0e3baf1ffeb04009de5f4f1ffeb00309de508d08de2010053e30740bde81900ff1a0000e0e3
1eff2fe1633a5c73797374656d5c617070735c746f6d627261696465725c6f75746669742e6461740000000072620000
''')),
}

def patch(name,data):
    """Each program is a small loader, the real program as gzip, and the offset of the gzip."""
    p=FILES[name]
    if hashlib.sha256(data).hexdigest()!=p['file']:sys.exit(name+' is not the v1.0 retail file, or it is already modified.')
    at,=struct.unpack('<I',data[-4:]);img=bytearray(zlib.decompress(data[at:-4],31))
    off=lambda a:a-p['base']+0x38
    for a,old,new in p['patches']:
        if struct.unpack_from('<I',img,off(a))[0]!=old:sys.exit(f'Unexpected code at {a:#x}')
        struct.pack_into('<I',img,off(a),new)
    img[off(p['cave']):off(p['cave'])+len(p['code'])]=p['code']
    if hashlib.sha256(img).hexdigest()!=p['image']:sys.exit('Unexpected result for '+name)
    c=zlib.compressobj(9,zlib.DEFLATED,-15,9);z=c.compress(img)+c.flush()
    return data[:at+10]+z+struct.pack('<III',zlib.crc32(img),len(img),at)

def main():
    ap=argparse.ArgumentParser(description='Add an Outfit option to Tomb Raider for N-Gage.')
    ap.add_argument('dump');ap.add_argument('-o','--output');a=ap.parse_args()
    src=os.path.normpath(a.dump)
    out=a.output or (src[:-4] if src.lower().endswith('.zip') else src)+' (Outfit option).zip'
    if os.path.abspath(out)==os.path.abspath(src):sys.exit('The output cannot be the dump itself.')
    if os.path.isdir(src):
        names=[os.path.join(r,x) for r,_,f in os.walk(src) for x in f]
        items=[(os.path.basename(os.path.abspath(src))+'/'+os.path.relpath(n,src).replace(os.sep,'/'),n) for n in sorted(names)]
        def read(n):
            with open(n,'rb') as f:return f.read()
    else:
        z=zipfile.ZipFile(src);items=[(i.filename,i.filename) for i in z.infolist() if not i.is_dir()];read=z.read
    done=[];now=time.localtime()[:6]
    try:
        with zipfile.ZipFile(out+'.part','w',zipfile.ZIP_DEFLATED) as o:
            for name,n in items:
                d=read(n)
                for f in FILES:
                    if name.lower().endswith(DIR+f):d=patch(f,d);done.append(f)
                i=zipfile.ZipInfo(name,now);i.compress_type=zipfile.ZIP_DEFLATED;i.external_attr=0o644<<16;o.writestr(i,d)
    except BaseException:
        if os.path.exists(out+'.part'):os.remove(out+'.part')
        raise
    if sorted(done)!=sorted(FILES):os.remove(out+'.part');sys.exit('The two game programs were not found in '+a.dump)
    os.replace(out+'.part',out);print('Done:',out)

if __name__=='__main__':
    main()

# ----------------------------------------------------------------------
# Source of the added code (ARM, for reference). "lea" loads the address
# of a text placed after the code, relative to the current position.
# ----------------------------------------------------------------------
# --- tombraider.app: placed at 0x10029e88
# texts:                       @ after the text table is filled: r0 = table
#  push {r4, r5, r6, lr}
#  mov r4, r0
#  bl #0x1001983c
#  mov r0, r4
#  bl #0x1001ee0c              @ language, 1 to 5
#  sub r5, r0, #1
#  cmp r5, #4
#  movhi r5, #0
#  lea r6, words
#  add r6, r6, r5, lsl #6
#  add r6, r6, r5, lsl #4
#  ldr r0, [r4]
#  add r0, r0, #0xa50
#  mov r1, r6
#  bl #0x10021b94
#  ldr r0, [r4]
#  add r0, r0, #0xa60
#  add r1, r6, #40
#  bl #0x10021b94
#  mov r0, r4
#  pop {r4, r5, r6, lr}
#  bx lr
# menu:                        @ after "Controls" is added: r5 = menu
#  push {r4, lr}
#  bl #0x10011934
#  bl get
#  add r4, r0, #165
#  mov r0, #0x2c
#  bl #0x100229cc              @ operator new
#  cmp r0, #0
#  beq menu_x
#  mov r1, r4
#  lea r2, name
#  bl #0x10021618              @ item that runs "toggle outfit"
#  mov r1, r0
#  mov r0, r5
#  bl #0x10011934              @ add to the menu
# menu_x:
#  pop {r4, lr}
#  bx lr
# toggle:                      @ "toggle <name>", name not known to the game
#  ldr r0, [sp, #0x50]
#  ldr r2, [sp, #0x54]
#  sub r2, r2, r0
#  cmp r2, #6
#  bne #0x1000baa8
#  lea r1, name
#  bl #0x10023a8c              @ memcmp
#  cmp r0, #0
#  bne #0x1000baa8
#  bl get
#  eor r0, r0, #1
#  bl set
#  bl #0x100117a4
#  mov r3, #1
#  strb r3, [r0, #5]           @ draw the menu again
#  b #0x1000baa8
# get:                         @ 0 AoD, 1 Classic
#  push {r4, r5, lr}
#  lea r0, setting
#  lea r1, rb
#  bl #0x1002397c              @ fopen
#  mov r5, #0
#  movs r4, r0
#  beq get_x
#  bl #0x10023afc              @ fgetc
#  cmp r0, #1
#  moveq r5, #1
#  mov r0, r4
#  bl #0x100239cc              @ fclose
# get_x:
#  mov r0, r5
#  pop {r4, r5, lr}
#  bx lr
# set:
#  push {r4, lr}
#  sub sp, sp, #4
#  str r0, [sp]
#  lea r0, setting
#  bl #0x1000d268              @ make the folders
#  lea r0, setting
#  lea r1, wb
#  bl #0x1002397c
#  movs r4, r0
#  beq set_x
#  mov r0, sp
#  mov r1, #4
#  mov r2, #1
#  mov r3, r4
#  bl #0x10023a3c              @ fwrite
#  mov r0, r4
#  bl #0x100239cc
# set_x:
#  add sp, sp, #4
#  pop {r4, lr}
#  bx lr
#
# --- tombraider.nax: placed at 0x45ef00
# open_retexture:              @ called instead of the game's open(path, 1, 1)
#  push {r0, r1, r2, lr}
#  sub sp, sp, #8
#  mov r3, #0
#  str r3, [sp]
#  lea r0, setting
#  lea r1, rb
#  bl #0x45b620                @ fopen
#  cmp r0, #0
#  beq checked
#  str r0, [sp, #4]
#  mov r3, r0
#  mov r0, sp
#  mov r1, #1
#  mov r2, #1
#  bl #0x45b630                @ fread, one byte
#  ldr r0, [sp, #4]
#  bl #0x45b720                @ fclose
# checked:
#  ldr r3, [sp]
#  add sp, sp, #8
#  cmp r3, #1
#  pop {r0, r1, r2, lr}
#  bne #0x41efc8               @ AoD: open the file as usual
#  mvn r0, #0                  @ Classic: "file not found"
#  bx lr
