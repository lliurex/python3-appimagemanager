#!/usr/bin/python3
import os,sys
import shutil
import subprocess
import time
import tempfile
import requests

class appmanager():
	def __init__(self):
		self.dbg=True
		self.usrPath=os.path.join(os.environ["HOME"],"Applications")
		self.sysPath=os.path.join("/opt","Applications")
	#def __init__

	def _debug(self,msg):
		if self.dbg:
			print("AppimageManager: {}".format(msg))
	#def _debug

	def _getRemoteApp(self,app):
		url=app
		output=tempfile.mktemp()
		if len(url)>0:
			content=requests.get(url,stream=True)
			progressA="Downloading "
			progress=["|","/","-","\\"]
			cont=0
			otime=time.time()
			with open(output,"wb") as f:
				for fchunk in content.iter_content(chunk_size=9082):
					if fchunk!=None:
						f.write(fchunk)
						if time.time()-otime>=0.2:
							out=progressA+progress[int(cont)]
							print(out,end="\r")
							cont+=1
							if cont>=len(progress):
								cont=0
							otime=time.time()
		return(output)
	#def _getRemoteApp

	def _extractFileFromAppimage(self,app,searchf,clean=True):
		extractedF=""
		lnk=None
		extension=searchf.split(".")[-1]
		os.chdir("/tmp")
		if clean==True:
			if os.path.exists("/tmp/squashfs-root"):
				for f in os.scandir("/tmp/squashfs-root"):
					if f.is_file():
						os.unlink(f.path)
					elif f.is_dir():
						shutil.rmtree(f.path)
		subprocess.run([app,"--appimage-extract",searchf],stderr=subprocess.STDOUT)
		if os.path.exists("/tmp/squashfs-root"):
			for f in os.scandir("/tmp/squashfs-root"):
				if f.name.endswith(extension):
					if f.is_symlink()==True:
						lnk=os.readlink(f)
					else:
						extractedF=f.path
		if lnk!=None:
			subprocess.run([app,"--appimage-extract",lnk],stderr=subprocess.STDOUT)
			extractedF=os.path.join("/","tmp","squashfs-root",lnk)
		return(extractedF)
	#def _extractFileFromAppimage
	
	def getAppData(self,app):
		data={'name':'','desc':'','exe':'','icon':'appimage-manager'}
		oldDir=os.getcwd()
	#	try:
	#		shutil.rmtree("/tmp","squashfs-root")
	#	except Exception as e:
	#		self._debug(e)
		subprocess.run(["chmod","+x",app])
		output=self._extractFileFromAppimage(app,"*.desktop")
		if output.endswith("desktop"):
			try:
				data["desktopPath"]=output
				with open(output,'r') as f:
					for line in f.readlines():
						if line.startswith("Exec"):
							data['exe']=line.split("=")[-1].strip()
						if line.startswith("Name="):
							data['name']=line.split("=")[-1].strip()
						if line.startswith("Icon"):
							data['icon']=line.split("=")[-1].strip()
							data['icon']=data["icon"].removesuffix(".png")
							data['icon']=data["icon"].removesuffix(".svg")
						if line.startswith("Comment="):
							data['desc']=line.split("=")[-1].strip()
			except Exception as e:
				print("getAppData: {}".format.format(e))
		if data['icon']!="appimage-manager":
			imgFormats=["svg","png"]
			for imgFormat in imgFormats:
				imgFile="{0}.{1}".format(data['icon'].strip(),imgFormat)
				self._debug("SEARCH ICON {0}".format(imgFile))
				output=self._extractFileFromAppimage(app,imgFile.strip(),clean=False)
				if os.path.exists(output):
					self._debug("Icon found at {}".format(imgFile))
					data['icon']=output
					break
		os.chdir(oldDir)
		self._debug("DATA: {}".format(data))
		return(data)
	#def _getAppData

	def _updateDesktopExec(self,desktopF,app):
		content=[]
		newContent=[]
		if os.path.exists(desktopF):
			with open(desktopF,"r") as f:
				content=f.readlines()
		for l in content:
			if l.lower().strip().startswith("exec="):
				l="Exec={}\n".format(app)
			newContent.append(l)
		if len(newContent)>0:
			with open(desktopF,"w") as f:
				f.writelines(newContent)
	#def _updateDesktopExec

	def installApp(self,app,name="",usr=None):
		if name=="":
			name=os.path.basename(app)
		if app.startswith("http"):
			app=self._getRemoteApp(app)
		retval=False
		destDir=self.sysPath
		if usr!=None:
			if not os.path.exists(self.usrPath):
				try:
					os.makedirs(self.usrPath)
				except:
					err=True
			destDir=self.usrPath
		else:
			if not os.path.exists(self.sysPath):
				try:
					os.makedirs(self.sysPath)
				except:
					err=True
		destDir=os.path.join(destDir,name)
		print("D: {}".format(destDir))
		print("A: {}".format(app))
		if os.path.isfile(app):
			try:
				shutil.copyfile(app,destDir)
			except Exception as e:
				self._debug(e)
		data=self.getAppData(app)
		if usr!=None:
			desktopPath=os.path.join(os.environ["HOME"],".local","share","applications",os.path.basename(data["desktopPath"]))
			iconPath=os.path.join(os.environ["HOME"],".local","share","icons",os.path.basename(data["icon"]))
		else:
			desktopPath=os.path.join("/","usr","share","applications",os.path.basename(data["desktopPath"]))
			icn=data["icon"]
			icn=icn.removeprefix("/tmp/squashfs-root/")
			iconPath=os.path.join("/",icn)
		for p in [desktopPath,iconPath]:
			if os.path.exists(os.path.dirname(p))==False:
				os.makedirs(os.path.dirname(p))
		if os.path.exists(data["desktopPath"]):
			shutil.copyfile(data["desktopPath"],desktopPath)
			self._updateDesktopExec(desktopPath,destDir)
			if os.path.exists(data["icon"]):
				shutil.copyfile(data["icon"],iconPath)
			retval=True
		return(retval)
	#def installApp

	def removeApp(self,app,usr=None):
		retval=False
		if os.path.isfile(app):
			data=self.getAppData(app)
			if usr!=None:
				desktopPath=os.path.join(os.environ["HOME"],".local","share","applications",os.path.basename(data["desktopPath"]))
				iconPath=os.path.join(os.environ["HOME"],".local","share","icons",os.path.basename(data["icon"]))
			else:
				desktopPath=os.path.join("/","usr","share","applications",os.path.basename(data["desktopPath"]))
				icn=data["icon"]
				icn=icn.removeprefix("/tmp/squashfs-root/")
				iconPath=os.path.join("/",icn)
			try:
				os.unlink(iconPath)
				os.unlink(desktopPath)
				os.remove(app)
				retval=True
			except Exception as e:
				self._debug(e)
		return(retval)
	#def removeApp
