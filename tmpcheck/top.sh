mkdir -p tmpcheck/top
for h in de1 de2 all; do
 curl -s -m 30 -A NightjarRadio -D tmpcheck/top/$h-h.txt "https://$h.api.radio-browser.info/json/stations/search?order=clickcount&reverse=true&hidebroken=true&limit=80" -o tmpcheck/top/$h-search.json
 curl -s -m 30 -A NightjarRadio -H "Origin: https://radio.churr.co.uk" -D tmpcheck/top/$h-th.txt "https://$h.api.radio-browser.info/json/stations/topclick/80" -o tmpcheck/top/$h-top.json
done
