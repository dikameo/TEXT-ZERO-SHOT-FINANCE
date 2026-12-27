#!/bin/sh
# Layanan model di belakang (127.0.0.1:8001), PHP melayani web dan api.php di port 7860.
python ml/server.py &
exec php -S 0.0.0.0:7860 -t public
