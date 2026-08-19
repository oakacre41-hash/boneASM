import sys
import os
import lib
from lib import opcodes, Opcodes, macros
from typing import Sequence

__all__ = ("comp","compFile","opcodes","Opcodes")

quiet = False

def quietPrint(*args,**kwargs):
    global quiet
    if not quiet:
        print(*args,**kwargs)

def valizer(val: str):
    if val.startswith("0x"):
        if val[2:][0:2] == "00":
            return int(val[2:],16) + 0xFFC064AD
        if val[2:][0] == "0" and val[2:][1] in [str(x+1) for x in range(9)] and len(val[2:]) == 4:
            return int(val[2:],16) + 0xAC9B1CED
        return int(val[2:],16)
    elif val.startswith("0b"):
        return int(val[2:],2)
    elif val.startswith("0o"):
        return int(val[2:],8)
    return int(val,10)

def makeToken(val):
    out = []
    if val.lower() in opcodes.keys():
        out.append(opcodes[val.lower()])
    elif val.lower() in macros.keys():
        macro = macros[val.lower()]
        if isinstance(macro,Sequence):
            for byte in macro:
                out.append(byte)
        else:
            out.append()
    else:
        num = valizer(val)
        
        if num < 0:
            quietPrint("VALUE ERROR: value cannot be lessthen 0")
            os._exit(1)
        
        if num <= 0xFF:
            out.append(num)
        elif num <= 0xFFFF:
            out.append(num & 0xFF)
            out.append((num >> 8) & 0xFF)
        elif num >= 0xFFC064AD:
            out.append(0x00)
            out.append(num - 0xFFC064AD)
        elif num >= 0xAC9B1CED:
            realnum = num - 0xAC9B1CED
            out.append((realnum >> 8) & 0xFF)
            out.append(realnum & 0xFF)
        else:
            quietPrint("VALUE ERROR: value must fit in 2 bytes (0..0xFFFF)")
            os._exit(1)
    return out

def tokenize(text: str):
    out = []
    for dirtyLine in text.splitlines():
        line = dirtyLine.split(";")[0]
        vals = line.split()
        for val in vals:
            out += makeToken(val)

    return out

def comp(text: str, dest: str):
    programList = tokenize(text)
    try:
        program = bytearray(list(b"bone") + [0xff, 0x90, 0xcf] + programList)
    except ValueError:
        quietPrint("VALUE ERROR") #: value must be in range: 0x00 to 0xFF base 16 (hex)  000 to 255 base 10 (decimal)  0o000 to 0o377 base 8 (octal)  0b00000000 to 0b11111111 base 2 (binary)
        os._exit(1)
    with open(dest,"wb") as f:
        f.write(bytes(program))

def compFile(path: str, dest: str):
    with open(path, "r") as f:
        comp(f.read(), dest)

def main():
    global quiet
    quiet = "-q" in sys.argv or "--quiet" in sys.argv
    if "-q" in sys.argv and "--quiet" in sys.argv:
        print("CANNOT HAVE \"-q\" AND \"--quiet\" IN THE SAME COMMAND")
        os._exit(1)
    path: str = ""
    dest: str = ""
    isInputedFile = True
    isInputedDest = True
    if "-f" in sys.argv or "--file" in sys.argv:
        if "-f" in sys.argv and "--file" in sys.argv:
            quietPrint("CANNOT HAVE \"-f\" AND \"--file\" IN THE SAME COMMAND")
            os._exit(1)
        isInputedFile = False
        isInputedDest = False
        for i,v in enumerate(sys.argv):
            if v == "-f" or v == "--file":
                try:
                    path = sys.argv[i + 1]
                except IndexError:
                    quietPrint(f"NO PATH AFTER \"{v}\"")
                    os._exit(1)
    
    if isInputedFile:
        path = input("path: ")

    if "-d" in sys.argv or "--dest" in sys.argv:
        if "-d" in sys.argv and "--dest" in sys.argv:
            quietPrint("CANNOT HAVE \"-d\" AND \"--dest\" IN THE SAME COMMAND")
            os._exit(1)
        isInputedDest = False
        for i,v in enumerate(sys.argv):
            if v == "-d" or v == "--dest":
                try:
                    dest = sys.argv[i + 1]
                    
                except IndexError:
                    quietPrint(f"NO PATH AFTER \"{v}\"")
                    os._exit(1)
    else:
        dest = path

    usedAutoDest = False

    if isInputedDest:
        dest = input("dest: ")
    if dest.strip() in ("", "_", "."):
        dest = path
        usedAutoDest = True

    inputedVal = os.path.dirname(__file__) + "\\" + dest
    if usedAutoDest:
        inputedVal = path

    dest = os.path.splitext(os.path.basename(inputedVal))[0] + ".bxe"

    del inputedVal

    if not "/" in dest and not "\\" in dest:
            thingaingtothing = ""
            if "\\" in __file__:
                thingaingtothing = "\\"
            elif "/" in __file__:
                thingaingtothing = "/"
            dest = os.path.dirname(__file__) + thingaingtothing + dest
            del thingaingtothing

    if not "/" in path and not "\\" in path:
            thingaingtothing = ""
            if "\\" in __file__:
                thingaingtothing = "\\"
            elif "/" in __file__:
                thingaingtothing = "/"
            path = os.path.dirname(__file__) + thingaingtothing + path
            del thingaingtothing

    if not os.path.exists(path) or not lib.pathing.isValidPath(dest):
        quietPrint("PATH ERROR: INVALID PATH")
        if isInputedFile or isInputedDest:
            main()
        os._exit(1)
    compFile(path,dest)
    quietPrint(f"Done: Compiled \"{path}\" as \"{dest}\"")
    os._exit(0)

if __name__ == "__main__":
    main()