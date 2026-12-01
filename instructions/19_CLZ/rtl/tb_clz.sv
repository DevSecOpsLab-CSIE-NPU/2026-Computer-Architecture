// CLZ 單元測試平台 (Testbench)
// 對應 CP4 硬體驗證：驗證 clz_unit 優先編碼器邏輯正確性

`timescale 1ns/1ps

module tb_clz;

    logic [31:0] in_val;
    logic [5:0]  out_leading_zeros;

    clz_unit dut (
        .in_val(in_val),
        .out_leading_zeros(out_leading_zeros)
    );

    initial begin
        $display("Time  in_val          CLZ  Expected");
        $display("----  ----------------  ---  --------");

        // 測試向量 1：bit 31 = 1，前導零 0
        in_val = 32'h80000000; #10;
        $display("%4t  %08x   %02d      0", $time, in_val, out_leading_zeros);

        // 測試向量 2：bit 30 = 1，前導零 1
        in_val = 32'h40000000; #10;
        $display("%4t  %08x   %02d      1", $time, in_val, out_leading_zeros);

        // 測試向量 3：16-bit 邊界，前導零 15
        in_val = 32'h00010000; #10;
        $display("%4t  %08x   %02d     15", $time, in_val, out_leading_zeros);

        // 測試向量 4：最低位元 = 1，前導零 31
        in_val = 32'h00000001; #10;
        $display("%4t  %08x   %02d     31", $time, in_val, out_leading_zeros);

        // 測試向量 5：全零邊界，前導零 32
        in_val = 32'h00000000; #10;
        $display("%4t  %08x   %02d     32", $time, in_val, out_leading_zeros);

        // 測試向量 6：多個相鄰位元，前導零 8
        in_val = 32'h00F00000; #10;
        $display("%4t  %08x   %02d      8", $time, in_val, out_leading_zeros);

        $finish;
    end

endmodule
