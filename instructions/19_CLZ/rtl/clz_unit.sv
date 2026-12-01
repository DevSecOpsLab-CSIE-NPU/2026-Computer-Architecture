// CLZ 優先編碼器單元（Count Leading Zeros）
// 對應 CP4 Datapath 設計：接在 EX stage，組合邏輯計算前導零個數
// 語義：rd = CLZ(rs1)，rs1 = 0 時 rd = 32，結果範圍 0..32
// 5-bit 輸出足以表示 0..32

module clz_unit #(
    parameter WIDTH = 32
) (
    input  logic [WIDTH-1:0] in_val,   // rs1 輸入
    output logic [$clog2(WIDTH):0] out_leading_zeros  // 前導零個數 (0..32)
);

    // 二分搜尋式優先編碼器，避免長鏈條組合邏輯成為 critical path
    logic [4:0] count;
    logic [WIDTH-1:0] x;

    always_comb begin
        x = in_val;
        count = 5'd0;

        if (x == 32'd0) begin
            count = 5'd32;
        end else begin
            // 檢查高 16 位元
            if (x[31:16] == 16'd0) begin
                count = count + 5'd16;
                x = {x[15:0], 16'd0};
            end
            // 檢查高 8 位元
            if (x[31:24] == 8'd0) begin
                count = count + 5'd8;
                x = {x[23:0], 8'd0};
            end
            // 檢查高 4 位元
            if (x[31:28] == 4'd0) begin
                count = count + 5'd4;
                x = {x[27:0], 4'd0};
            end
            // 檢查高 2 位元
            if (x[31:30] == 2'd0) begin
                count = count + 5'd2;
                x = {x[29:0], 2'd0};
            end
            // 檢查高 1 位元
            if (x[31] == 1'b0) begin
                count = count + 5'd1;
            end
        end

        out_leading_zeros = count;
    end

endmodule
