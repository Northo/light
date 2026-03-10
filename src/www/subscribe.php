<?php
$email = $_POST["email"];
$output = exec(escapeshellcmd("light subscribe $email 2>&1"));
echo "$output";
?>
