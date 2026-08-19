from pathlib import PurePath
from typing import Callable

class Opcodes:
    def __init__(self,con):
        self._con = con
        self.nameByteMapper = {}
        self.byteNameMapper = {}
        self.nameArgsMapper = {}
        self.byteArgsMapper = {}
        self.nameCallMapper = {}
        self.byteCallMapper = {}
        self.names = []
        self.bytes = []
        self.args = []
        for name,byte,arg in con:
            self.nameByteMapper[name] = byte
            self.nameArgsMapper[name] = arg
            self.nameCallMapper[name] = None
            self.byteNameMapper[byte] = name
            self.byteArgsMapper[byte] = arg
            self.byteCallMapper[byte] = None
            self.names.append(name)
            self.bytes.append(byte)
            self.args.append(arg)
    def __getitem__(self, key):
        return self.nameByteMapper[key]
    def keys(self):
        return self.nameByteMapper.keys()
    def addCaller(self,func,opcode):
        self.nameCallMapper[opcode] = func
        self.byteCallMapper[self.nameByteMapper[opcode]] = func


#    name   byte  args
opcodes: Opcodes = [
    ("nop", 0x00, 0),
    ("hlt", 0xFF, 0),
    ("jmp", 0x01, 2),
    ("sta", 0xE0, 2),
    ("lda", 0xD0, 2)
] # TODO add more opcodes

opcodes = Opcodes(opcodes)

macros = {
    
} | {f"TMP{i}": [0x1,i] for i in range(256)}

def opcode(fn: Callable):
    opcodes.addCaller(fn,fn.__name__.lower())
    fn.__is_opcode__ = True
    return fn

def isOpcode(func: Callable):
    return getattr(func,"__is_opcode__",False)


class pathing:
    def isValidPath(path_str: str) -> bool:
        try:
            PurePath(path_str)
            if "\0" in path_str:
                return False
            return True
        except (ValueError, TypeError):
            return False

def new(thing: object):
    return thing.__class__(thing)