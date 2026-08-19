import os
import sys
from lib import new, opcodes, opcode, Opcodes, isOpcode

__all__ = ("opcodes","run","runFile","CPU","getUint16","Opcodes","isOpcode")

quiet = False

def quietPrint(*args,**kwargs):
    if not quiet:
        print(*args,**kwargs)

def getUint16(a,b):
    def read_u16_le(data, i=0):
        return data[i] | (data[i+1] << 8)
    return read_u16_le([a,b],0)
# example
#getUint16(0x34, 0x12) -> 0x1234

@opcode
def NOP(cpu: CPU):
    pass

@opcode
def HLT(cpu: CPU):
    cpu.stop()

@opcode
def JMP(cpu: CPU):
    args = cpu.getArgs()
    cpu.pc = getUint16(args[0],args[1])
    cpu.sleep(1)

@opcode
def STA(cpu: CPU):
    args = cpu.getArgs()
    cpu.ram[getUint16(args[0],args[1])] = cpu.regA

@opcode
def LDA(cpu: CPU):
    args = cpu.getArgs()
    cpu.regA = cpu.ram[getUint16(args[0],args[1])]


class CPU:
    def __init__(self,running=False):
        self.ram = bytearray([0 for i in range(0xFFFF+1)])
        self.pc = 0x4000
        self.running = running
        self.sleepTime = 0
        self.regA = 0
        self.regX = 0
        self.regY = 0
        self.tmpRegs = []
    
    def stop(self):
        self.running = False
    
    def clockPc(self):
        tmp = new(self.pc)
        args = len(self.getArgs())
        if self.sleepTime == 0:
            self.pc += args + 1
        else:
            self.sleepTime += 1
        self.sleepTime = 0 if self.sleepTime < 0 else self.sleepTime
        return tmp
    def sleep(self,time):
        self.sleepTime = time

    def read(self,where):
        try:
            return self.ram[where]
        except IndexError:
            os._exit(1)
    def write(self,where,val):
        try:
            self.ram[where]
        except IndexError:
            os._exit(1)
        tmp = new(self.ram[where])
        self.ram[where] = val
        return tmp

    def getArgs(self):
        out = bytearray()
        opbyte = self.read(self.pc)
        args = opcodes.byteArgsMapper[opbyte]
        if args == 0:
            return 0
        for i in range(args):
            out.append(self.read(self.pc+i+1))
        return bytes(out)

def run(program: bytes, quietIt=False, startingCpu: CPU | None = None):
    if startingCpu is None:
        cpu: CPU = CPU()
    else:
        cpu: CPU = startingCpu
    
    cpu.running = True

    for i,v in enumerate(program[7:]):
        try:
            cpu.ram[0x4000+i] = v
        except IndexError:
            os._exit(1) # too long of a program

    while cpu.running:
        byte = cpu.read(cpu.getPc())
        try:
            opcodes.byteCallMapper[byte](cpu)
        except KeyError:
            os._exit(1) # bad opcode
        cpu.clockPc()

def runFile(path: str, quietIt=False):
    if not os.path.exists(path):
        quietPrint("PATH ERROR: invalid path")
        os._exit(1)
    with open(path,"rb") as f:
        run(f.read(),quietIt)

def main():
    global quiet
    quiet = "-q" in sys.argv or "--quiet" in sys.argv
    if "-q" in sys.argv and "--quiet" in sys.argv:
        print("CANNOT HAVE \"-q\" AND \"--quiet\" IN THE SAME COMMAND")
        os._exit(1)
    path: str = ""
    isInputed = True
    if "-f" in sys.argv or "--file" in sys.argv:
        if "-f" in sys.argv and "--file" in sys.argv:
            print("CANNOT HAVE \"-f\" AND \"--file\" IN THE SAME COMMAND")
            os._exit(1)
        isInputed = False
        for i,v in enumerate(sys.argv):
            if v == "-f" or v == "--file":
                try:
                    path = sys.argv[i + 1]
                except IndexError:
                    print(f"NO PATH AFTER \"{v}\"")
                    os._exit(1)
    
    if isInputed:
        path = input("path: ")

    if not "/" in path and not "\\" in path:
            thingaingtothing = ""
            if "\\" in __file__:
                thingaingtothing = "\\"
            elif "/" in __file__:
                thingaingtothing = "/"
            path = os.path.dirname(__file__) + thingaingtothing + path
            del thingaingtothing

    if not os.path.exists(path) or not os.path.isfile(path):
        print("PATH ERROR: invalid path")
        if isInputed:
            main()
        os._exit(1)
    
    runFile(path,quiet)

if __name__ == "__main__":
    main()