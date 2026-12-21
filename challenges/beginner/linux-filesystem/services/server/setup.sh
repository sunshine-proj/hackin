# Runs while the image is built: creates the archive and sets owners and permissions.
set -eu

for year in 2017 2018 2019 2020 2021 2022; do
  mkdir -p "/srv/reports/$year"
  for quarter in 1 2 3 4; do
    echo "Report for quarter $quarter of $year. Nothing unusual." \
      > "/srv/reports/$year/q$quarter.txt"
  done
done
mv /srv/unfinished /srv/reports/2019/.unfinished

for shelf in a b c d e f; do
  mkdir -p "/srv/shared/shelf-$shelf"
  for box in 1 2 3 4 5 6 7 8; do
    echo "Box $box on shelf $shelf: empty." > "/srv/shared/shelf-$shelf/box-$box.txt"
  done
done
chown -R otto:otto /srv/shared
mv /srv/marta.txt /srv/shared/shelf-d/box-6.txt
chown marta:marta /srv/shared/shelf-d/box-6.txt

chown -R root:root /srv/vault /srv/reports
chmod -R u=rwX,go=rX /srv /opt/home
chmod 711 /srv/vault
