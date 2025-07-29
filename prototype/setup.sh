#!/bin/sh

read -n1 -r -p 'Create new Python venv? (y/n): '
echo
case "$REPLY" in
    y|Y) rm -r .venv;\
        python -m venv .venv ;;
esac

read -n1 -r -p 'Install pip packages? (y/n): '
echo
case "$REPLY" in
    y|Y) .venv/bin/pip3 install numpy matplotlib pillow scikit-image ;;
esac
