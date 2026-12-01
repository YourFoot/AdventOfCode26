# AdventOfCode26
my attempt at this years advent of code using a custom isa emulator written in python
-------------------------------------------------
i wrote this emulator in early 2024, heavily based off of Paul law's relay computer, which is based off of the RC-3, which is is based off of Dr Harry porter's relay computer.
the following is the original readme:
-------------------------------------------------
Hello! this document explains the instruction set and architecture of the D.R.A.G.O.N. C.64 emulator
its a basic 8bit von neumann architecture with 
4 8bit general purpose registers
2 split 16bit general purpose registers
256 possible instructions(69 are unused and 10 are redundant totaling 177 unique instructions)
4 flags for conditional jumping called Sign Carry Zero and NotZero
64KiB / 65536 bytes / 2^16 bytes

Registers
 the first four are called:
 A B C D
 A and B are used by the ALU(arithmetic and logic unit)
 more on that later
 
 the next four are called:
 M1 M2 X Y
 the pairs M1,M2(a.k.a. M) and XY are also addressable as 16 bit registers
 X is used to store results from ALU operations
 Y is also used by the ALU if you use a multiply instruction
 
 there are also an internal register
 J is the Jump register, it is used by the Jump Load Store instructions
 you can transfer values into the J register, but not out
 
Flags
 Flags are set when an alu or fset instruction is used
 alu operations set flags based on the contents of the x register
 Sign is set if the top bit/highest value bit of X is a 1
 Carry is set when numbers exceed 8 bits
 Zero is set if x is zero
 NotZero is set if x is not zero
 
ALU
 The ALU has 16 instructions split into two groups 
 (though a couple of them are arguably in the wrong group)
 Logic
  Nop //does nothing
  Xor //results in a bitwise exclusive or of the values in A and B
  Or  //bitwise or of A and B
  And //bitwise and of A and B
  Not //bitwise not of the value in A
  Nand//bitwise Nand of A and B
  Pass//passes the value of A through to X
  Clr //resets all flags to the default state
 Arithmetic
  Sub //subtracts B from A, will set carry flag if B is larger
  Add //adds A and B sets carry flag acordingly
  Neg //returns the twos compliment of A
  Inc //adds 1 to A and puts it in X will set carry flag accordingly
  Dec //subtracts 1 from A and puts it in X, will set carry flag if A is 0
  Mlt //multiples A and B puts result in XY x is low order byte y is high order, will set carry if result is greater than 255
  Shl //shifts the bits of A to the left one place, lowest value bit is set to 0
  Rot //similar to shl but the low value bit is set to the value of the carry flag and then the carry flag is set to the initial value of the highest value bit

Instructions!!!
 in its current form the emulator requires you to load in programs using the Load() function
 in the load function you put a list of all the instructions and data in hex 0x00 - 0xff
 along with the address in memory that you would like your program to start which defaults to 0x0000
 there are several instruction groups each with several variants
 without further adieu:
 
 Move8 0x00 - 0x3f
  move instructions are 1 byte long
  the move8 instruction transfers values between the 8 bit registers and is a single byte
  transfering the contents of a register to itself will clear the register
  all move8 instructions in binary follow this format:
   00 SSS DDD
   SSS is the source register and DDD is the destination register
   000 corresponds to register A and 111 corresponds to register Y
 
 Jump 0x40 to 0x5f
  jump instructions are 3 bytes long
  addresses are in big endian format so 0x12 0x34 will take you to address 0x3412
  when you jump you begin executing instructions one byte after your destination
  so 0x12 0x34 would effectively take you to 0x3413. confusing, i know.
  jump instructions in binary are formated like this:
   010 Signflag Carryflag Zeroflag NotZeroflag Return
   the jump will execute if any of the set flag conditions are met
   so 010 0 0 1 1 0 will always jump because the zero and not zero flags always opposites
   01000000 will never jump
   setting the return bit will store the current address on the stack
 
 Store / Load a.k.a. Data 0x60 to 0x7f
  Data instructions can be 1 or 3 bytes long
  Data instructions move a value from a register to a location in memory or vise versa
  these instructions can be broken down into 4 groups load, store, jload, and jstore
  they follow these patterns
  Load
   01100 RRR, addsressLow, addressHigh
   RRR being the register to load data into
  Store
   01101 RRR, addressLow, addressHigh
  JLoad
   01110 RRR
   the values currently in J are used as the address
  JStore
   01111 RRR
 
 Stack 0x80 to 0x8f
  the stack is located in memory from 0xff00 to 0xffff
  you can still access this portion of memory using Data instructions
  there are two types of stack instructions Push and Pop
  Push takes a value and puts it on top of the stack
  Pop takes the value off the top of the stack replacing it with 0x00
  Push follows this pattern:
   10000 RRR
  Pop follows this one:
   10001 RRR
  if you put more than 256 bytes onto the stack without taking them off you get a...
  stack overflow!?!?!?
  so unless you want the emulator to call you stupid for asking questions on a site dedicated to asking questions, use the stack responsibly
 
 Set 0x90 to 0x97
  set instructions are two bytes long
  Set is used to, get this, set a value in a register
  they follow this pattern:
   10010 RRR, value
 
 Move16 0x98 to 0x9e
  move16 is 1 byte long
  this instruction moves values between 16 bit registers
  there isnt much of a pattern so ill list them all:
   10011 000 XY to M
   10011 001 XY to J
   10011 010 M to XY
   10011 011 M to J
   10011 100 PC to XY
   10011 101 PC to M
   10011 110 PC to J
   Whats PC you say?
   that's the program counter, it contains our current address in memory
 
 Halt 0x9f
  halt is a one byte instruction
  it stops the emulator from continuing to emulate
  its value is 10011111 of 0x9f, use it well
 
 IO 0xa0
  io instructions are 2 bytes long
  every io instruction starts with 10100000 or 0xa0
  the next byte follows this pattern:
   I/O RRR PPPP
   a 1 in I/O represents input
   pppp represents the port, currently only port 0 is supported
  input fetches (ascii) keystrokes, which are buffered, then puts it in the destination Register
  meaning it gets the oldest keystroke that has not yet been processed
  this feature is still buggy and doesnt work for every key
  
  output currently prints the ascii character related to the value in the specified register
  
  RSR 0xa1
   RSR means Return from Sub Routine
   it pulls the top two values off the stack and jumps to that address
   it is intended to be used with jump instructions where the las bit is set to 1
   but you can use it any time you like
  
  JJump 0xa2
   JJump jumps to whatever address is currently in the J register
  
  Unused 0xa3 to 0x a7
  
  Fset 0xa8 to 0xaf
   Fset is one byte and is used to change flags without doing an alu operation
   Fset instructions all start with 10101;
    the last 3 bits determine the flag changes
    000 sets the sign flag to 0
    001 sets the sign flag to 1
    010 sets the carry flag to 0
    011 sets the carry flag to 1
    100 sets the zero flag to 0
    101 sets the zero flag to 1
    110 sets the NotZero flag to 0 Redundant
    111 sets the NotZero flag to 1 doubly Redundant
    the zero and not zero flag ALWAYS mirror eachother, Fset cannot change this
  
  Unused 0xb0 to 0xef
  
  ALU 0xf0 to 0xff
   the alu instructions were mentioned before, their values are as follows:
    11110000  Nop
    11110001  Xor
    11110010  Or
    11110011  And
    11110100  Not
    11110101  Nand
    11110110  Pass
    11110111  Clr
    11111000  Sub
    11111001  Add
    11111010  Neg
    11111011  Inc
    11111100  Dec
    11111101  Mult
    11111110  Shl
    11111111  Rot

--
each solution is included as some pseudo code and then a load() command to be pasted in place of the hello world example in the emulator
