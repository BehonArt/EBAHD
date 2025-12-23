    .include "macros/function.inc"

    .text
    .global func_01ff8000
    arm_func_start func_01ff8000
func_01ff8000: ; 0x01ff8000
    stmdb sp!, {lr}
    mov ip, #0x4000000
    add ip, ip, #0x210
    ldr r1, [ip, #-0x8]
    cmp r1, #0x0
    ldmeqia sp!, {pc}
    ldmia ip, {r1, r2}
    ands r1, r1, r2
    ldmeqia sp!, {pc}
    mov r3, #0x80000000
.L_01ff8028:
    clz r0, r1
    bics r1, r1, r3, lsr r0
    bne .L_01ff8028
    mov r1, r3, lsr r0
    str r1, [ip, #0x4]
    rsbs r0, r0, #0x1f
    ldr r1, .L_01ff8050
    ldr r0, [r1, r0, lsl #0x2]
    ldr lr, .L_01ff8054
    bx r0
.L_01ff8050: .word data_027c0000
.L_01ff8054: .word func_01ff8058
    arm_func_end func_01ff8000

    .global func_01ff8058
    arm_func_start func_01ff8058
func_01ff8058: ; 0x01ff8058
    mov r2, #0x1
    mov r3, #0x0
    ldr ip, .L_01ff81a4
    ldr ip, [ip, #0x0]
    cmp ip, #0x0
    beq .L_01ff80a8
.L_01ff8070:
    str r2, [ip, #0x64]
    str r3, [ip, #0x78]
    str r3, [ip, #0x7c]
    ldr r0, [ip, #0x80]
    str r3, [ip, #0x80]
    mov ip, r0
    cmp ip, #0x0
    bne .L_01ff8070
    ldr ip, .L_01ff81a4
    str r3, [ip, #0x0]
    str r3, [ip, #0x4]
    ldr ip, .L_01ff81a8
    mov r1, #0x1
    strh r1, [ip, #0x0]
.L_01ff80a8:
    ldr ip, .L_01ff81a8
    ldrh r1, [ip, #0x0]
    cmp r1, #0x0
    ldreq pc, [sp], #0x4
    mov r1, #0x0
    strh r1, [ip, #0x0]
    mov r3, #0xd2
    msr cpsr_c, r3
    add r2, ip, #0x8
    ldr r1, [r2, #0x0]
.L_01ff80d0:
    cmp r1, #0x0
    ldrneh r0, [r1, #0x64]
    cmpne r0, #0x1
    ldrne r1, [r1, #0x68]
    bne .L_01ff80d0
    cmp r1, #0x0
    bne .L_01ff80f8
.L_01ff80ec:
    mov r3, #0x92
    msr cpsr_c, r3
    ldr pc, [sp], #0x4
.L_01ff80f8:
    ldr r0, [ip, #0x4]
    cmp r1, r0
    beq .L_01ff80ec
    ldr r3, [ip, #0xc]
    cmp r3, #0x0
    beq .L_01ff8120
    stmdb sp!, {r0, r1, ip}
    mov lr, pc
    bx r3
    ldmia sp!, {r0, r1, ip}
.L_01ff8120:
    str r1, [ip, #0x4]
    mrs r2, spsr
    str r2, [r0, #0x0]!
    stmdb sp!, {r0, r1}
    add r0, r0, #0x0
    add r0, r0, #0x48
    ldr r1, .L_01ff81ac
    blx r1
    ldmia sp!, {r0, r1}
    ldmib sp!, {r2, r3}
    stmib r0!, {r2, r3}
    ldmib sp!, {r2, r3, ip, lr}
    stmib r0!, {r2, r3, r4, r5, r6, r7, r8, r9, r10, r11, ip, sp, lr}^
    stmib r0!, {lr}
    mov r3, #0xd3
    msr cpsr_c, r3
    stmib r0!, {sp}
    stmdb sp!, {r1}
    add r0, r1, #0x0
    add r0, r0, #0x48
    ldr r1, .L_01ff81b0
    blx r1
    ldmia sp!, {r1}
    ldr sp, [r1, #0x44]
    mov r3, #0xd2
    msr cpsr_c, r3
    ldr r2, [r1, #0x0]!
    msr spsr_fc, r2
    ldr lr, [r1, #0x40]
    ldmib r1!, {r0, r1, r2, r3, r4, r5, r6, r7, r8, r9, r10, r11, ip, sp, lr}^
    mov r0, r0
    stmda sp!, {r0, r1, r2, r3, ip, lr}
    ldmia sp!, {pc}
.L_01ff81a4: .word data_027c0060
.L_01ff81a8: .word data_020b9df8
.L_01ff81ac: .word func_0200f8fc
.L_01ff81b0: .word func_0200f890
    arm_func_end func_01ff8058

    .global func_01ff81b4
    arm_func_start func_01ff81b4
func_01ff81b4: ; 0x01ff81b4
    mov ip, #0x4000000
    str ip, [ip, #0x208]
    ldr r1, .L_01ff824c
    add r1, r1, #0x3fc0
    add r1, r1, #0x3c
    mov r0, #0x0
    str r0, [r1, #0x0]
    ldr r1, .L_01ff8250
.L_01ff81d4:
    ldrh r0, [r1, #0x0]
    and r0, r0, #0xf
    cmp r0, #0x1
    bne .L_01ff81d4
    mov r0, #0x100
    strh r0, [r1, #0x0]
    mov r0, #0x0
    ldr r3, .L_01ff8254
    ldr r4, [r3, #0x0]
    ldr r1, .L_01ff8258
    mov r2, #0x80
    bl func_01ff8264
    str r4, [r3, #0x0]
    ldr r1, .L_01ff825c
    mov r2, #0x80
    bl func_01ff8264
    ldr r1, .L_01ff8250
.L_01ff8218:
    ldrh r0, [r1, #0x0]
    and r0, r0, #0xf
    cmp r0, #0x1
    beq .L_01ff8218
    mov r0, #0x0
    strh r0, [r1, #0x0]
    ldr r3, .L_01ff8260
    ldr ip, [r3, #0x24]
    mov lr, ip
    ldr r11, .L_01ff825c
    ldmia r11, {r0, r1, r2, r3, r4, r5, r6, r7, r8, r9, r10}
    mov r11, #0x0
    bx ip
.L_01ff824c: .word data_027c0000
.L_01ff8250: .word 0x4000180
.L_01ff8254: .word 0x27ffd9c
.L_01ff8258: .word 0x27ffd80
.L_01ff825c: .word 0x27fff80
.L_01ff8260: .word 0x27ffe00
    arm_func_end func_01ff81b4

    .global func_01ff8264
    arm_func_start func_01ff8264
func_01ff8264: ; 0x01ff8264
    add ip, r1, r2
.L_01ff8268:
    cmp r1, ip
    stmltia r1!, {r0}
    blt .L_01ff8268
    bx lr
    arm_func_end func_01ff8264

    .global func_01ff8278
    arm_func_start func_01ff8278
func_01ff8278: ; 0x01ff8278
    stmdb sp!, {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    sub sp, sp, #0x4
    ldr r4, .L_01ff8374
    ldr r3, .L_01ff8378
    ldr r4, [r4, #0x0]
    and r3, r0, r3
    bic r4, r4, #0x7000000
    orr r10, r4, #0xa1000000
    rsb r9, r3, #0x0
    ldr r4, .L_01ff837c
.L_01ff82a0:
    ldr r3, [r4, #0x0]
    ands r3, r3, #0x80000000
    bne .L_01ff82a0
    ldr r3, .L_01ff8380
    mov r4, #0x80
    cmp r9, r2
    addge sp, sp, #0x4
    strb r4, [r3, #0x0]
    add r0, r0, r9
    ldmgeia sp!, {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    bxge lr
    ldr r3, .L_01ff8384
    ldr ip, .L_01ff837c
    ldr r5, .L_01ff8388
    ldr r4, .L_01ff838c
    mov r7, r0, lsr #0x8
    mov r6, #0xb7
    mov lr, #0x0
.L_01ff82e8:
    strb r6, [r5, #0x0]
    mov r8, r0, lsr #0x18
    strb r8, [r4, #0x0]
    ldr r8, .L_01ff8390
    mov r11, r0, lsr #0x10
    strb r11, [r8, #0x0]
    ldr r8, .L_01ff8394
    strb r7, [r8, #0x0]
    ldr r8, .L_01ff8398
    strb r0, [r8, #0x0]
    ldr r8, .L_01ff839c
    strb lr, [r8, #0x0]
    ldr r8, .L_01ff83a0
    strb lr, [r8, #0x0]
    ldr r8, .L_01ff83a4
    strb lr, [r8, #0x0]
    str r10, [ip, #0x0]
.L_01ff832c:
    ldr r8, [ip, #0x0]
    ands r11, r8, #0x800000
    beq .L_01ff8350
    cmp r9, #0x0
    ldr r11, [r3, #0x0]
    blt .L_01ff834c
    cmp r9, r2
    strlt r11, [r1, r9]
.L_01ff834c:
    add r9, r9, #0x4
.L_01ff8350:
    ands r8, r8, #0x80000000
    bne .L_01ff832c
    cmp r9, r2
    add r7, r7, #0x2
    add r0, r0, #0x200
    blt .L_01ff82e8
    add sp, sp, #0x4
    ldmia sp!, {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    bx lr
.L_01ff8374: .word 0x27ffe60
.L_01ff8378: .word 0x1ff
.L_01ff837c: .word 0x40001a4
.L_01ff8380: .word 0x40001a1
.L_01ff8384: .word 0x4100010
.L_01ff8388: .word 0x40001a8
.L_01ff838c: .word 0x40001a9
.L_01ff8390: .word 0x40001aa
.L_01ff8394: .word 0x40001ab
.L_01ff8398: .word 0x40001ac
.L_01ff839c: .word 0x40001ad
.L_01ff83a0: .word 0x40001ae
.L_01ff83a4: .word 0x40001af
    arm_func_end func_01ff8278

    .global func_01ff83a8
    arm_func_start func_01ff83a8
func_01ff83a8: ; 0x01ff83a8
    stmdb sp!, {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    sub sp, sp, #0x4
    ldr r0, .L_01ff8468
    ldr r10, [r0, #0x0]
    cmp r10, #0x8000
    blo .L_01ff83d0
    ldr r1, .L_01ff846c
    mov r0, r10
    mov r2, #0x160
    bl func_01ff8278
.L_01ff83d0:
    ldr r5, .L_01ff8470
    ldr r4, .L_01ff8474
    ldr r3, .L_01ff8478
    ldr r2, .L_01ff847c
    ldr r1, .L_01ff8480
    ldr r9, [r5, #0x0]
    ldr r0, .L_01ff8484
    ldr r8, [r4, #0x0]
    ldr r7, [r3, #0x0]
    ldr r6, [r2, #0x0]
    ldr r5, [r1, #0x0]
    ldr r4, [r0, #0x0]
    bl func_0200ac88
    mov r11, r0
    bl func_02009b20
    bl func_02009b14
    mov r0, r11
    bl func_0200ac9c
    bl func_02009be8
    bl func_02009bdc
    add r9, r9, r10
    cmp r9, #0x8000
    rsblo r0, r9, #0x8000
    addlo r8, r8, r0
    sublo r7, r7, r0
    movlo r9, #0x8000
    add r6, r6, r10
    mov r0, r9
    mov r1, r8
    mov r2, r7
    bl func_01ff8278
    mov r0, r6
    mov r1, r5
    mov r2, r4
    bl func_01ff8278
    add sp, sp, #0x4
    ldmia sp!, {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    bx lr
.L_01ff8468: .word 0x27ffc2c
.L_01ff846c: .word 0x27ffe00
.L_01ff8470: .word 0x27ffe20
.L_01ff8474: .word 0x27ffe28
.L_01ff8478: .word 0x27ffe2c
.L_01ff847c: .word 0x27ffe30
.L_01ff8480: .word 0x27ffe38
.L_01ff8484: .word 0x27ffe3c
    arm_func_end func_01ff83a8

    .global func_01ff8488
    arm_func_start func_01ff8488
func_01ff8488: ; 0x01ff8488
    stmdb sp!, {lr}
    sub sp, sp, #0x4
    ldr r0, .L_01ff84c0
.L_01ff8494:
    ldrh r1, [r0, #0x0]
    cmp r1, #0x0
    beq .L_01ff8494
    ldr r0, .L_01ff84c4
    mov r1, #0x0
    strh r1, [r0, #0x0]
    bl func_01ff83a8
    bl func_01ff81b4
    add sp, sp, #0x4
    ldmia sp!, {lr}
    bx lr
.L_01ff84c0: .word data_020ba140
.L_01ff84c4: .word 0x4000208
    arm_func_end func_01ff8488

    .global func_01ff84c8
    arm_func_start func_01ff84c8
func_01ff84c8: ; 0x01ff84c8
    stmdb sp!, {r4, lr}
    mov ip, #0xc
    mul r4, r0, ip
    add ip, r4, #0x4000000
    ldr lr, .L_01ff8520
    str r1, [ip, #0xb0]
    add r4, r4, lr
    str r2, [r4, #0x4]
    str r3, [r4, #0x8]
    ldr r1, [lr, #0x0]
    cmp r0, #0x0
    ldr r0, [lr, #0x0]
    moveq r1, #0x0
    streq r1, [r4, #0x0]
    streq r1, [r4, #0x4]
    ldreq r0, .L_01ff8524
    ldr r1, .L_01ff8520
    streq r0, [r4, #0x8]
    ldr r0, [r1, #0x0]
    ldr r0, [r1, #0x0]
    ldmia sp!, {r4, lr}
    bx lr
.L_01ff8520: .word 0x40000b0
.L_01ff8524: .word 0x81400001
    arm_func_end func_01ff84c8

    .global func_01ff8528
    arm_func_start func_01ff8528
func_01ff8528: ; 0x01ff8528
    stmdb sp!, {lr}
    sub sp, sp, #0x4
    mov ip, #0xc
    mul lr, r0, ip
    ldr r0, .L_01ff855c
    add ip, lr, #0x4000000
    str r1, [ip, #0xb0]
    add r0, lr, r0
    str r2, [r0, #0x4]
    str r3, [r0, #0x8]
    add sp, sp, #0x4
    ldmia sp!, {lr}
    bx lr
.L_01ff855c: .word 0x40000b0
    arm_func_end func_01ff8528

    .global func_01ff8560
    arm_func_start func_01ff8560
func_01ff8560: ; 0x01ff8560
    stmdb sp!, {r4, r5, r6, r7, lr}
    sub sp, sp, #0x4
    mov r7, r0
    mov r6, r1
    mov r5, r2
    mov r4, r3
    bl func_0200ac88
    mov r1, #0xc
    mul r3, r7, r1
    add r1, r3, #0x4000000
    ldr r2, .L_01ff85cc
    str r6, [r1, #0xb0]
    add r3, r3, r2
    str r5, [r3, #0x4]
    str r4, [r3, #0x8]
    ldr r1, [r2, #0x0]
    cmp r7, #0x0
    ldr r1, [r2, #0x0]
    moveq r2, #0x0
    streq r2, [r3, #0x0]
    ldreq r1, .L_01ff85d0
    streq r2, [r3, #0x4]
    streq r1, [r3, #0x8]
    bl func_0200ac9c
    add sp, sp, #0x4
    ldmia sp!, {r4, r5, r6, r7, lr}
    bx lr
.L_01ff85cc: .word 0x40000b0
.L_01ff85d0: .word 0x81400001
    arm_func_end func_01ff8560

    .global func_01ff85d4
    arm_func_start func_01ff85d4
func_01ff85d4: ; 0x01ff85d4
    stmdb sp!, {r4, r5, r6, r7, lr}
    sub sp, sp, #0x4
    mov r7, r0
    mov r6, r1
    mov r5, r2
    mov r4, r3
    bl func_0200ac88
    mov r1, #0xc
    mul r3, r7, r1
    ldr r1, .L_01ff8620
    add r2, r3, #0x4000000
    str r6, [r2, #0xb0]
    add r1, r3, r1
    str r5, [r1, #0x4]
    str r4, [r1, #0x8]
    bl func_0200ac9c
    add sp, sp, #0x4
    ldmia sp!, {r4, r5, r6, r7, lr}
    bx lr
.L_01ff8620: .word 0x40000b0
    arm_func_end func_01ff85d4

