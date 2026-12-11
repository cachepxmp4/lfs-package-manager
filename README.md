**lfspkg** **also don't expect this to be a full fledged package manager, this really isnt a very complicated script.*


lfspkg is a ~400 line python3 package manager for LFS 12.4 (sysvinit).
scrapes the BLFS and SLFS 12.4 books directly. resolves dependencies and stuff, uses nproc for compiling.

(nproc checks how many CPU cores you have and uses all of them during compilation.)

**features**

 searches BLFS and SLFS 12.4 index and caches them locally (and GLFS if you uncomment the 7th line inside of the lfspkg source code)
 checks for existing packages. if found, asks the user whether they want to reinstall the package or not
 reuses existing tarballs found in /sources
 snapshots /usr, /etc, and /opt before and after install to log files into /var/lib/lfspkg/(pkg).list
 falls back to printing the book's install instructions (most of the time)

**installation**

sh
wget -O lfspkg https://raw.githubusercontent.com/cachepxmp4/lfs-package-manager/main/lfspkg-v3.py

su -c "install -m 755 lfspkg /usr/local/bin/lfspkg"

**usage**

lfspkg info <pkg> <- gives information about the packages dependencies, and the instructions for manually installing said package.

lfspkg <pkg> <- finds and installs said package inputted by the user.

lfspkg list <- lists all packages installed using lfspkg

lfspkg remove <pkg> removes said package inputted by the user.

lfspkg clean --all <- clears cache and index.

lfspkg clean <- nearly the same as the --all flag, just cleans less

lfspkg <- prints the commands that lfspkg has to offer






**UNINSTALL SCRIPT SOON**

**UNINSTALL SCRIPT SOON**

**UNINSTALL SCRIPT SOON**

**UNINSTALL SCRIPT SOON**

**UNINSTALL SCRIPT SOON**

**UNINSTALL SCRIPT SOON**

**UNINSTALL SCRIPT SOON**

**UNINSTALL SCRIPT SOON**

**UNINSTALL SCRIPT SOON**

**UNINSTALL SCRIPT SOON**

**UNINSTALL SCRIPT SOON**

**UNINSTALL SCRIPT SOON**

**UNINSTALL SCRIPT SOON**

**UNINSTALL SCRIPT SOON**
