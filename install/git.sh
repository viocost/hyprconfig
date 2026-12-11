#!/bin/env bash
git config --global user.email "viocost@gmail.com"
git config --global user.name "Konstantin Y. Rybakov"

curdir=$(pwd)

# Prepare
if [[ ! -d ~/.ssh ]]; then
	mkdir ~/.ssh
fi
chmod 700 ~/.ssh

git clone -b master https://gitlab.com/viocost/wallpapers.git ~/wallpapers

# The SSH private key lives in Bitwarden, whose desktop app serves it through
# its own agent, so nothing secret is written to ~/.ssh. The ssh config and
# public key are linked from this repo by symlinks.sh. (The steghide/gpg copy in
# ~/wallpapers stays as an offline backup, see secret-management/.)
export SSH_AUTH_SOCK="$HOME/.bitwarden-ssh-agent.sock"
dev_pubkey="$(cut -d' ' -f1,2 "$curdir/ssh/dev_key.pub")"

until ssh-add -L 2>/dev/null | grep -qF "$dev_pubkey"; do
	echo "dev_key is not available from the Bitwarden SSH agent yet."
	echo "Start bitwarden-desktop, log in, turn on Settings -> Enable SSH agent,"
	echo "and make sure the dev_key SSH key item is in the vault."
	read -p "Press Enter to check again, or type 'skip' to clone secrets later (./install.sh git): " answer
	if [[ "${answer,,}" == skip ]]; then
		echo "Skipping secrets; rerun ./install.sh git once Bitwarden is set up."
		exit 0
	fi
done
echo "dev_key is available from the Bitwarden SSH agent"

cd ~

git clone git@gitlab.com:viocost/secrets &&
cd secrets &&
./unpack.sh &&

cd raw

for i in $(ls -A); do
	ln -s $(pwd)/$i $(readlink -f ~/.local/)
done

cd $curdir
