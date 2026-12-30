import os


def show_banner():
    os.system("cls" if os.name == "nt" else "clear")
    print(
        """
   ___   _____ ___ _____ _   _ _____ 
  / _ \ / ____|_   |_   _| \ | |_   _|
 | | | |\___ \  | |   | | |  \| | | | 
 | |_| |___) | | |  _| |_| |\  | | | 
  \___/|____/  |_| |_____|_| \_| |_| 
                                     
   [+] PUBLIC URL & TIKTOK OSINT TOOLS"""
    )
