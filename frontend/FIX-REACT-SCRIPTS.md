# Fix: react-scripts not found

## Problem
```
'react-scripts' 不是内部或外部命令，也不是可运行的程序
或批处理文件。
```

This error means `react-scripts` is not installed in your `node_modules` directory.

---

## Solution (Choose One)

### Option 1: Use the Install Script (Easiest)

Navigate to the frontend folder and double-click:
```
frontend/install-deps.bat
```

This will install all necessary npm packages including `react-scripts`.

### Option 2: Manual Installation

Open Command Prompt (not PowerShell) and run:

```bash
cd d:\Projects\Python\chat_test\frontend
npm install
```

This installs all dependencies listed in `package.json`, including `react-scripts`.

### Option 3: Install react-scripts Directly

```bash
cd d:\Projects\Python\chat_test\frontend
npm install react-scripts --save
```

---

## What Was Updated

1. **Updated `package.json`** - Added `react-scripts` to dependencies
2. **Created `install-deps.bat`** - Batch script for easy installation

---

## After Installation

Once installation is complete, you can run:

```bash
npm start
```

This will start the React development server on `http://localhost:3000`

---

## If You Still Get Errors

### Error: "npm is not recognized"
- Make sure Node.js is installed: `node --version`
- Add Node.js to PATH or use full path: `C:\Program Files\nodejs\npm install`

### Error: "PowerShell execution policy"
- Use **Command Prompt** (cmd.exe) instead of PowerShell
- Or run: `npm install` from Command Prompt

### Error: "node_modules folder doesn't exist"
- This is normal, it will be created during `npm install`
- Make sure you have internet connection

### Error: "disk space issue"
- node_modules can be large (~500MB)
- Ensure you have at least 1GB free disk space

---

## Quick Fix Checklist

- [ ] Read this file
- [ ] Run `install-deps.bat` from frontend folder
- [ ] Wait for installation to complete
- [ ] Run `npm start`
- [ ] Browser opens to http://localhost:3000
- [ ] Success! 🎉

---

## Still Need Help?

1. Make sure you're in the correct directory: `d:\Projects\Python\chat_test\frontend`
2. Check Node.js is installed: `node --version` should show version
3. Check npm is installed: `npm --version` should show version
4. Try deleting `node_modules` folder and run `npm install` again
5. Try clearing npm cache: `npm cache clean --force`

---

Made with ❤️ ✨
