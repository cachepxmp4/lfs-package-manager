lfspkg

a ~400-line python3 package manager for LFS 12.4 (sysvinit).
scrapes the BLFS and SLFS 12.4 books directly so you don't need a separate ports tree or build recipes. resolves dependencies and stuff, uses nproc for compiling. (nproc checks how many CPU cores you have and uses all of them during compilation.)

features

• searches BLFS and SLFS 12.4 index and caches them locally
• checks for existing packages. if found, asks the user whether they want to reinstall the package or not
• reuses existing tarballs found in /sources (you can change that)
• snapshots /usr, /etc, and /opt before and after install to log files into /var/lib/lfspkg/(pkg).list
• falls back to printing the book's install instructions (most of the time)

install

sh
wget -O lfspkg https://raw.githubusercontent.com/cachepxmp4/lfs-package-manager/main/lfspkg-v3.py
su -c "install -m 755 lfspkg /usr/local/bin/lfspkg"

usage

lfspkg info fastfetch
lfspkg htop
lfspkg list
lfspkg remove htop

