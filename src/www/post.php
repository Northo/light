<?php
$output = exec(escapeshellcmd("light add"));
echo "$output";
if ($output == "Slukking registrert.") {
	exec("light notify > /dev/null 2>&1 &"); # mail in background
}
?>
