# python3-appimagemanager
Python module for appimage management

# Usage

```
from appimagemanager import appmanager
manager=appmanager()
manager.installApp("/tmp/local.appimage",user=True) #Copies /tmp/local.appimage to ~/Applications of current user and generates the user .desktop 
manager.installApp("/tmp/local.appimage") #Copies /tmp/local.appimage to /opt/Applications of current user and generates the system .desktop 
manager.installApp("http://remote/remote.appimage") #Download and install remote.appimage
manager.removeApp("/path/to/app.appimage") #Removes the app
manager.gerAppData("/path/to/app.appimage") #Returns a dict with some info extracted from app.appimage
```
