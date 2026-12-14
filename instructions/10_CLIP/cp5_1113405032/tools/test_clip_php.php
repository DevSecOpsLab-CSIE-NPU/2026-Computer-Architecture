<?php
// 單獨測試 decInstr()、ctrlUnit()、ctrlAlu()、ALU() 的 CLIP 實作（在容器內執行）
error_reporting(E_ALL & ~E_DEPRECATED);
require '/var/www/html/src/functions.php';
$_SESSION = array('XLEN' => 32);
$bad = 0;
function check($name, $got, $want) {
  global $bad;
  $ok = strval($got) === strval($want);
  if (!$ok) $bad++;
  echo ($ok ? 'PASS' : 'FAIL') . "  $name = $got" . ($ok ? '' : "（預期 $want）") . PHP_EOL;
}
foreach (array('clip a0, a0' => '0205050B', 'clip a0, a1' => '0205850B', 'clip t0, t1' => '0203028B') as $asm => $hex) {
  $bin = decInstr($asm, 32);
  check($asm, strtoupper(str_pad(base_convert($bin, 2, 16), 8, '0', STR_PAD_LEFT)), $hex);
}
$bin = decInstr('clip a0, a1', 32);
check('ctrlUnit', implode(' ', ctrlUnit($bin)), '100000 00000 10');
$alu = ctrlAlu('10', 1, 0, hexdec('0B'));
check('ctrlAlu', $alu, '10111');
check('ctrlAlu funct7=0（THRESHOLD，不是 CLIP）', ctrlAlu('10', 0, 0, hexdec('0B')), '');
check('instrName', instrName(hexdec('0B'), 0, 1, 0), 'clip');
check('instrType', instrType(hexdec('0B')), 'R');
foreach (array(200 => 127, -200 => -128, 50 => 50, 127 => 127, 128 => 127, -128 => -128, -129 => -128, 0 => 0,
               2147483647 => 127, -2147483648 => -128) as $x => $y)
  check("ALU clip($x)", ALU($alu, $x, 0), $y);
echo $bad ? "RESULT: FAIL ($bad)\n" : "RESULT: ALL PASS\n";
exit($bad ? 1 : 0);
