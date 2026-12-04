ENTRY(_start)
SECTIONS { .text 0 : { *(.text) } .data 0x400 : { *(.data) } }
