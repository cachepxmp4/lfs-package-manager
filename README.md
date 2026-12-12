**lfspkg** **also don't expect this to be a full fledged package manager, this really isnt a very complicated script.*


lfspkg is a ~400 line python3 package manager for LFS 12.4 (sysvinit).
scrapes the BLFS and SLFS 12.4 books directly. resolves dependencies and stuff, uses nproc for compiling.

(nproc checks how many CPU cores you have and uses all of them during compilation.)

**features**

 checks for existing packages. if found, asks the user whether they want to reinstall the package or not
 reuses existing tarballs found in /sources (if said package is already installed. or if its just there.)
 snapshots /usr, /etc, and /opt before and after install to log files into /var/lib/lfspkg/(pkg).list
 falls back to printing the book's install instructions if the automated install fails. (some times)

**installation**


wget -O lfspkg https://raw.githubusercontent.com/cachepxmp4/lfs-package-manager/main/lfspkg-v3.py

su -c "install -m 755 lfspkg /usr/local/bin/lfspkg"


**removal**

su -c "rm -f /usr/local/bin/lfspkg"

su -c "rm -rf /var/lib/lfspkg /var/tmp/lfspkg-cache /var/tmp/lfspkg-build*"



**usage**

lfspkg info <pkg> <- gives information about the packages dependencies, and the instructions for manually installing said package.

lfspkg <pkg> <- finds and installs said package inputted by the user.

lfspkg list <- lists all packages installed using lfspkg

lfspkg remove <pkg> removes said package inputted by the user.

lfspkg clean --all <- clears cache and index.

lfspkg clean <- nearly the same as the --all flag, just cleans less

lfspkg <- prints the commands that lfspkg has to offer


*ok* have fun, remember. **THIS ONLY SEARCHES THE BLFS/SLFS BOOKS FOR INPUTTED PACKAGE, SO DON'T BE SURPRISED WHEN A PACKAGE YOU WANT DOESEN'T EXIST** Ok, thanks for listening to my speech. goodbye
