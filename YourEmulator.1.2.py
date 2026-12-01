"""
This is an emulator for a relay computer called D.R.A.G.O.N. C.64 
that i designed, but haven't built because relays are expensive.
why is it called that you ask? because its cool😎. also its an acronym

Discreet
Relay
Array (for)
General
Operations (and)
Numerical
Computation
64         /the amount of ram

i dont usually comment my code, but i tried my best for y'all🥰
also i included a hello world program at the bottom, un-comment it to use it
"""
#settup stuff, boring🥱
from pynput import keyboard
import threading
import queue
keystroke_buffer = queue.Queue()
def on_press(key):
    try:
        keystroke_buffer.put(key.char)
    except AttributeError:
        keystroke_buffer.put(str(key))
listener = keyboard.Listener(on_press=on_press)
listener.start()
#system memory and such
#Registers
    #general purpose(ish)
Register = bytearray(10)# A B C D [M1 M2] [X Y] [J1 J2]
    #Registers A to D are plain old 8 bit general purpose
    #the pairs M1,M2 and X,Y are also 8 bit general purpose registers, but also suport use as 16 bit registers
    #the J registers are used by the Jump Load and Store instructions, so its best to avoid keeping valuable data in there
    #internal use
ProgramCounter = bytearray(2) # this is our current location in memory
IRegister = bytearray(1) #this is the value we have just pulled from memory to execute/use
StackPointer  =bytearray(1) #this points to a location in the last 256 bytes of memory for use as the stack
Memory = bytearray(65536) # a reasonably sized variable no doubt, 64KiB of memory
Flags  = bytearray(1) #used for conditional jumps, based on the last Logic or Arithmetic operation, the bits represent x x x Sign(highest value bit) Carry Zero NotZero x
Halted = False
names = {
0:"A",1:"B",2:"C",3:"D",4:"M1",5:"M2",6:"X",7:"Y",8:"J",9:"J"}
# icky programing 🤢🤮
#if you read further, please don't judge my programming
#instructions
def Move8():
    S,D = ((IRegister[0]>>3)&0x07),(IRegister[0]&0x07)
    Register[D] = Register[S]*(S!=D)
    #print(f"Move {names[S]} to {names[D]}")
def Jump():
    global Register
    global ProgramCounter
    #print("try Jump")
    if Flags[0]&IRegister[0] !=0:#do jump
        if IRegister[0]&0x01:#store current address to stack
            Move16(6)
            push(9)
            push(8)
            #print(f"save address {hex((Register[8]+(256*Register[9])))} and ",end ="")
        Advance()
        Fetch()
        Register[8] = IRegister[0]
        Advance()
        Fetch()
        Register[9] = IRegister[0]
        ProgramCounter[0] = Register[8]
        ProgramCounter[1] = Register[9]
        #print(f"Jump to {hex((Register[8]+(256*Register[9])))}")
    else:#dont jump
        #print("Don't Jump")
        Advance()
        Advance()
def Data():
    global Register
    global Memory
    a = IRegister[0]&0x07
    b = IRegister[0]&0x08
    if IRegister[0]&0x10==0:# put desired address into J
        Advance()
        Fetch()
        Register[8] = IRegister[0]
        Advance()
        Fetch()
        Register[9] = IRegister[0]
    else:
        #print("J", end ="")
        pass
    if (b)==0x00:#load from memory to register
        #print(f"Load {names[a]} from {hex((Register[8]+(256*Register[9])))}")
        Register[a] = Memory[Register[8]+(256*Register[9])]
    else:#store from register to memory
        #print(f"Store {names[a]} to {hex((Register[8]+(256*Register[9])))}")
        Memory[Register[8]+256*Register[9]] = Register[a]
def pop(a = 12):
    global Register
    global Memory
    global StackPointer
    if a==12:
        a = IRegister[0]&0x07
    #print(f"pop {names[a]}")
    Register[a] = Memory[0xff00+StackPointer[0]]
    Memory[0xff00+StackPointer[0]] = 0
    StackPointer[0] = (StackPointer[0]+255)&0xff
def push(a = 12):
    global Register
    global Memory
    global StackPointer
    if a==12:
        a = IRegister[0]&0x07
    #print(f"push {names[a]}")
    StackPointer[0] = (StackPointer[0]+1)&0xff
    Memory[0xff00+StackPointer[0]] = Register[a]
def Set():
    global Register
    a = IRegister[0]&0x07
    Advance()
    Fetch()
    Register[a] = IRegister[0]
    #print(f"Set {names[a]} to {Register[a]}")
def Move16(a = 0):
    if a==0:
        a = IRegister[0]&0x07#for some reason setting a default value wasnt working
    global ProgramCounter
    global Register
    if a ==0:#xy to M
        #print("XY to M")
        Register[4] = Register[6]
        Register[5] = Register[7]
    elif a ==1:#xy to J
        #print("XY to J")
        Register[8] = Register[6]
        Register[9] = Register[7]
    elif a ==2:#M to XY
        #print("M to XY")
        Register[6] = Register[4]
        Register[7] = Register[5]
    elif a ==3:#M to J
        #print("M to J")
        Register[8] = Register[4]
        Register[9] = Register[5]
    elif a ==4:# PC to XY
        #print("PC to XY")
        Register[6] = ProgramCounter[0]
        Register[7] = ProgramCounter[1]
    elif a ==5:# PC to M
        #print("PC to M")
        Register[4] = ProgramCounter[0]
        Register[5] = ProgramCounter[1]
    else:# PC to J
        #print("PC to J")
        Register[8] = ProgramCounter[0]
        Register[9] = ProgramCounter[1]
def Halt():
    global Halted
    Halted = True
def IO():
    #print("IO")
    global Register
    Advance()
    Fetch()
    port = IRegister[0]&0x0f
    data = (IRegister[0]>>4)&0x07
    if port==0:#currently the only supported port
        if IRegister[0]&0x80: #in
            if not keystroke_buffer.empty():
                key = keystroke_buffer.get()
                if len(key) == 1:
                    Register[data] = int(ord(key))&0xff
                else:
                    Register[data] = 0x00
            else:
                Register[data] = 0x00
        else:#out
            print(chr(Register[data]),end = "")
    else:#eventually i want to have something here to emulate external storage
        pass
def Misc1():#currently houses JJump and RSR, room for 5 more instructions
    global ProgramCounter
    if IRegister[0]==0xa1:
        #print("RSR")
        pop(8)
        pop(9)
        ProgramCounter[0:1] = Register[8:9]
        Advance()
        Advance()
    else:
        #print("JJump")
        ProgramCounter[0:1] = Register[8:9]    
def Fset(a = IRegister[0]&0x07, C = 0):
    global Flags
    if Register[6]:#determine zero or not zero
        z = 0x02
    else:
        z = 0x04
    if a == 0x08:#reset the flags normaly
        Flags[0] = ((Register[6]&0x10)|(C<<3)|z)
    elif a == 0x09:#clear the flags(sets not zero)
        Flags[0] = 0x30
    elif a == 0x00:
        #print(set Sign to 0)
        Flags[0] = Flags[0]&0x0e
    elif a == 0x01:
        #print(set Sign to 1)
        Flags[0] = Flags[0]|0x08
    elif a == 0x02:
        #print(set Carry to 0)
        Flags[0] = Flags[0]&0x16
    elif a == 0x03:
        #print(set Carry to 1)
        Flags[0] = Flags[0]|0x04
    elif (a == 0x04) or(a == 0x07):
        #print(set Zero to 0/NotZero to 1)
        Flags[0] = (Flags[0]&0x18)|0x02
    elif (a == 0x05) or(a == 0x06) :
        #print(set Zero to 1/NotZero to 0)
        Flags[0] = (Flags[0]&0x18)|0x04
def Misc2():# room for 64 instructions
    return
def Logic():
    global Register
    a = IRegister[0]&0x07
    if a ==0:#no op
        pass
    elif a ==1:#xor
        #print("Xor")
        Register[6] = Register[0] ^ Register[1]
    elif a ==2:#or
        #print("Or")
        Register[6] = Register[0] | Register[1]
    elif a ==3:#and
        #print("And")
        Register[6] = Register[0] & Register[1]
    elif a ==4:#not
        #print("Not")
        Register[6] = ~Register[0]
    elif a ==5:#Nand
        #print("Nand")
        Register[6] = ~(Register[0] & Register[1])
    elif a ==6:# pass
        #print("Pass")
        Register[6] = Register[0]
    if a ==7:#clear
        #print("Clear")
        Fset(9)
    else:#buisness as usual
        Fset(8)
def Arithmatic():
    global Register
    a = IRegister[0]&0x07
    c =0
    if a ==0:#sub
        #print("Sub")
        a = Register[0] - (256+Register[1])
        if Register[0]<Register[1]:
            c=1
        Register[6] = a&0xff
    elif a ==1:#add
        #print("Add")
        a = Register[0] + Register[1]
        Register[6] = a&0xff
        if a >255:
            c=1
    elif a ==2:#neg
        #print("Negate")
        Register[6] = (~Register[0]+1)&0xff
    elif a ==3:#inc
        #print("Inc")
        a = Register[0]+1
        Register[6] = a&0xff
        if a >255:
            c =1
    elif a ==4:#dec
        #print("Dec")
        a = 256+Register[0]-1
        Register[6] = a&0xff
        if a <256:
            c =1
    elif a ==5:#mult
        #print("Mult")
        Register[6] = (Register[0] * Register[1])&0xff
        Register[7] = ((Register[0] * Register[1])>>8)&0xff
        if Register[7]:
            c = 1
    elif a ==6:#shl
        #print("Shift left")
        Register[6] = (Register[0]<<1)&0xff
    else:#rot
        #print("Rotate left")
        Register[6] = (Register[0]<<1)&0xff +(Flags[0]>>3)&0x01
        c = Register[0]>>7
    Fset(8,c)
    
#control
def Fetch():
    global IRegister
    IRegister[0] = Memory[ProgramCounter[0]+(ProgramCounter[1]<<8)]
def Execute():
    if IRegister[0] <= 0x3f:
        Move8()
    elif IRegister[0] <= 0x5f:
        Jump()
    elif IRegister[0] <= 0x7f:
        Data()
    elif IRegister[0] <= 0x87:
        push()
    elif IRegister[0]<=0x8f:
        pop()
    elif IRegister[0]<=0x97:
        Set()
    elif IRegister[0]<=0x9e:
        Move16()
    elif IRegister[0]==0x9f:
        Halt()
    elif IRegister[0]==0xa0:
        IO()
    elif IRegister[0]<=0xa7:
        Misc1()
    elif IRegister[0]<=0xaf:
        Fset()
    elif IRegister[0]<=0xef:
        Misc2()
    elif IRegister[0]<=0xf7:
        Logic()
    else:
        Arithmatic()
        
def Advance():
    global ProgramCounter
    ProgramCounter[0] = (ProgramCounter[0]+1)&0xff
    if ProgramCounter[0]==0:#carries low byte to high byte
        ProgramCounter[1] = (ProgramCounter[1]+1)&0xff
def Load(b,start = 0):# load programs in by making a list[instruction,instruction] and optionally specify where you want it to start in memory
    global Memory
    for i in range (len(b)):
        Memory[i+start] = b[i]
def Run():
    Fset(6)
    while not Halted:
        Fetch()
        Execute()
        Advance()
#Hello World!
Load([0x92,0x0d,0x11,0xf8,0x44,0x1f,0x00,0x91,0x12,0xfb,0x30,0xf9,0x99,0x73,0xa0,0x30,0x46,0x01,0x00,0x48,0x65,0x6c,0x6c,0x6f,0x20,0x57,0x6f,0x72,0x6c,0x64,0x21,0x0a,0x9f])
Run()

