<?php
require __DIR__ . '/www/src/functions.php';

$_SESSION['XLEN'] = 32;

$vectors = array(
  array(0x00000000, 0x00000000),
  array(0x00000001, 0x80000000),
  array(0x0000000F, 0xF0000000),
  array(0x12345678, 0x1E6A2C48),
  array(0x80000000, 0x00000001),
  array(0xFFFFFFFF, 0xFFFFFFFF)
);

foreach ($vectors as $index => $vector) {
  $input = $vector[0];
  $expected = $vector[1];
  $actual = ALU("11100", (string)$input, "0");
  $actualBits = GMPToBin($actual, 32, 0);
  $actualUnsigned = BinToGMP($actualBits, 1);
  if ((int)$actualUnsigned !== $expected) {
    fwrite(STDERR, sprintf("ALU vector %d failed: got 0x%08X expected 0x%08X\n", $index + 1, $actualUnsigned, $expected));
    exit(1);
  }
}

$machineCode = BinToGMP(decInstr('bitrev a0, a1', 32), 1);
if ((int)$machineCode !== 0x0205950B) {
  fwrite(STDERR, sprintf("Assembler failed: got 0x%08X expected 0x0205950B\n", $machineCode));
  exit(1);
}

$sameRegisterCode = BinToGMP(decInstr('bitrev a0, a0', 32), 1);
if ((int)$sameRegisterCode !== 0x0205150B) {
  fwrite(STDERR, sprintf("Assembler same-register case failed: got 0x%08X expected 0x0205150B\n", $sameRegisterCode));
  exit(1);
}

if (instrType(0x0B) !== 'R' || instrName(0x0B, 1, 1, 0) !== 'bitrev') {
  fwrite(STDERR, "Instruction type/name decode failed\n");
  exit(1);
}

echo "BITREV PHP CLI tests: ALU 6/6 PASS; decInstr 2/2 PASS; type/name PASS\n";
