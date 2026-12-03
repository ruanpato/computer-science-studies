# The plans of a party, with everything that conch has in common with sh: both run this file and print the same.
# It reads guests.txt in the folder where it runs, and writes in a folder that it makes and removes.
mkdir plans && cp guests.txt plans && cd plans || exit 1

echo '== Who comes'
sort guests.txt | uniq > list.txt
cat < list.txt

echo '== How many'
wc -l < list.txt

echo '== The music'
hire-a-dj 2> problems.txt || echo "no DJ (status $?), so Brutus will sing"

echo '== What to bring'
export SNACK='fried  ants'
echo "$SNACK" > shopping.txt; echo lemonade >> shopping.txt
cat list.txt shopping.txt 2>&1 |
  tr a-z A-Z |
  tail -n 2

echo '== Two things at the same time'
sort -r guests.txt > backwards.txt & sort guests.txt > forwards.txt
wait
head -n 1 backwards.txt forwards.txt | grep the

cd ..; rm -r plans
exit 0
