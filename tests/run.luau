--!strict
-- Test runner: lune run tests/run.luau. Loads Roblox-style modules with a fake `script` object.
-- lune run tests/run.luau export <folder> writes the county out for the Python scripts in models/.
local fs = require("@lune/fs")
local process = require("@lune/process")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local function parentOf(path: string): string
	return string.match(path, "^(.*)/[^/]+$") :: string
end

-- Index files up front: fs calls yield, which is not allowed inside __index.
local files: { [string]: boolean } = {}
local dirs: { [string]: boolean } = {}
local function scan(dir: string)
	dirs[dir] = true
	for _, name in fs.readDir(dir) do
		local path = dir .. "/" .. name
		if fs.isDir(path) then
			scan(path)
		else
			files[path] = true
		end
	end
end
scan("./src")
scan("./tests")
scan("./models")

local function resolve(dir: string, name: string): string?
	for _, candidate in { dir .. "/" .. name .. ".luau", dir .. "/" .. name .. "/init.luau" } do
		if files[candidate] then
			return candidate
		end
	end
	return if dirs[dir .. "/" .. name] then dir .. "/" .. name else nil
end

local function makeNode(path: string): any
	local base = if dirs[path] or path == "." then path else parentOf(path)
	local function findChild(_: any, name: string): any
		local child = resolve(base, name)
		return if child then makeNode(child) else nil
	end
	return setmetatable({
		_path = path,
		Name = string.match(path, "([^/]+)%.luau$") or string.match(path, "[^/]+$"),
		FindFirstChild = findChild,
		WaitForChild = function(self, name)
			return assert(findChild(self, name), "no child " .. name .. " of " .. path)
		end,
		IsA = function(_, class)
			return class == "ModuleScript" and files[path] == true
		end,
	}, {
		__index = function(_, key: string): any
			if key == "Parent" then
				return makeNode(parentOf(path))
			end
			return assert(findChild(nil, key), "no child " .. key .. " of " .. path)
		end,
	})
end

local baseEnv: { [string]: any } = table.clone(getfenv() :: any)
for name, value in
	{
		Vector3 = roblox.Vector3,
		Color3 = roblox.Color3,
		CFrame = roblox.CFrame,
		math = math,
		table = table,
		string = string,
		os = os,
		print = print,
	} :: { [string]: any }
do
	baseEnv[name] = value
end

-- globals overlay the fake Roblox env; replacements pre-seed module results by file path.
local function newLoader(
	globals: { [string]: any }?,
	replacements: { [string]: any }?
): (string) -> any
	local cache: { [string]: any } = table.clone(replacements or {})
	local function load(file: string): any
		if cache[file] == nil then
			local env = table.clone(baseEnv)
			for key, value in globals or {} do
				env[key] = value
			end
			env.script = makeNode(file)
			env.require = function(node: any): any
				if type(node) == "string" then
					return require(node) :: any -- lune's own modules, for scripts that only run here
				end
				return load(rawget(node, "_path") :: string)
			end
			local chunk = luau.load(
				fs.readFile(file),
				{ debugName = file, environment = env, codegenEnabled = true }
			)
			cache[file] = chunk()
		end
		return cache[file]
	end
	return load
end

local load = newLoader()

local passed, failed = 0, 0
-- `files` and `readFile` let a spec check source text, e.g. what a folder's modules export.
local T = {
	newLoader = newLoader,
	node = makeNode,
	args = process.args,
	files = files,
	readFile = fs.readFile,
	run = process.exec,
	temp = process.env.TMPDIR or "/tmp",
	writeFile = fs.writeFile,
	writeDir = fs.writeDir,
	lune = function(name: string): any
		return require("@lune/" .. name) :: any
	end,
}
function T.loader(globals: { [string]: any }): (any) -> any
	local loadModule = newLoader(globals)
	return function(node: any): any
		return loadModule(rawget(node, "_path") :: string)
	end
end

function T.test(name: string, fn: () -> ())
	local ok, err = pcall(fn)
	if ok then
		passed += 1
		print("  ok   " .. name)
	else
		failed += 1
		print("  FAIL " .. name .. "\n       " .. tostring(err))
	end
end
function T.eq(a: any, b: any, msg: string?)
	if a ~= b then
		error(`{msg or "eq"}: expected {tostring(b)}, got {tostring(a)}`, 2)
	end
end
function T.ok(v: any, msg: string?)
	if not v then
		error(msg or "expected truthy", 2)
	end
end

if process.args[1] == "export" then
	local out = assert(process.args[2], "export needs a folder")
	fs.writeDir(out)
	for name, body in load("./models/county_export.luau")(load, true) do
		fs.writeFile(out .. "/" .. name, body)
	end
	process.exit(0)
end

-- `lune run tests/run.luau <name>` runs only tests/<name>.luau (without .luau).
local only = process.args[1]
local names = if only then { only .. ".luau" } else fs.readDir("tests")
table.sort(names)
for _, name in names do
	if only or string.match(name, "%.spec%.luau$") then
		print(name)
		local spec = load("./tests/" .. name)
		spec(T)
	end
end
print(`\n{passed} passed, {failed} failed`)
if failed > 0 then
	error("tests failed")
end
