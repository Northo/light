<?php
header("Content-Type: application/json; charset=UTF-8");
$answer = exec("./light.py status");
echo "$answer";
?>
