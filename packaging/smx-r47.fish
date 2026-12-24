function smx-r47 --description "SMX-R47 Studio (no args: GUI, with args: CLI)"
    if test (count $argv) -eq 0
        python3 __APP_DIR__/main.py &
        disown
    else
        python3 __APP_DIR__/main.py --cli $argv
    end
end
