<?php
declare(strict_types=1);
// Fallback for the exact lowercase entrance when mod_rewrite is unavailable.
header('Location: /TK-Group/', true, 301);
exit;
