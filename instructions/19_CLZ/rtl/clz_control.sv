// CLZ 指令控制訊號產生器
// 對應 CP4 Control Unit 修改：偵測 custom-0 CLZ 指令並產生控制訊號
// 指令格式：R-type，opcode = 7'b0001011，funct3 = 3'b000，funct7 = 7'b0000000，rs2 = x0

module clz_control (
    input  logic [6:0]  opcode,
    input  logic [2:0]  funct3,
    input  logic [6:0]  funct7,
    output logic        is_clz,       // 指令為 CLZ
    output logic        clz_en,       // CLZ 執行使能
    output logic        mem_read,     // 記憶體讀使能 (CLZ = 0)
    output logic        mem_write,    // 記憶體寫使能 (CLZ = 0)
    output logic        reg_write     // 暫存器寫使能 (CLZ = 1，若 rd != x0)
);

    localparam OPCODE_CUSTOM0 = 7'b0001011;
    localparam FUNCT3_CLZ     = 3'b000;
    localparam FUNCT7_CLZ     = 7'b0000000;

    always_comb begin
        is_clz  = (opcode == OPCODE_CUSTOM0) &&
                  (funct3 == FUNCT3_CLZ)   &&
                  (funct7 == FUNCT7_CLZ);

        clz_en  = is_clz;

        // CLZ 不讀不寫記憶體
        mem_read  = 1'b0;
        mem_write = 1'b0;

        // CLZ 需要寫回 rd（控制層級假設 rd != x0，細節在 WB stage 再確認）
        reg_write = is_clz;
    end

endmodule
