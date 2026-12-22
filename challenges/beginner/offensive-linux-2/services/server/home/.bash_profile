# Login shells read this file, which then reads the interactive settings.
if [ -f "$HOME/.bashrc" ]; then
    . "$HOME/.bashrc"
fi
