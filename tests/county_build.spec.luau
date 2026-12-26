--!strict
-- Runs tools/county.luau from start to end outside Studio, with stand-ins for the few things only Studio has.
return function(T: any)
	T.test("the Studio build script runs to the end", function()
		local roblox = T.lune("roblox")
		local make = roblox.Instance.new
		local place = make("DataModel")
		local workspace, storage = place:GetService("Workspace"), place:GetService("ServerStorage")
		make("Terrain").Parent = workspace

		local tiles, wet, deepest = 0, 0, 0
		local function check(size: any, list: any, name: string)
			local x, y, z = size.X / 4, size.Y / 4, size.Z / 4
			T.ok(#list == x and #list[1] == y and #list[x][y] == z, name .. " is the wrong size")
		end
		local function region(r: any): any
			for _, v in
				{
					r.CFrame.Position.X - r.Size.X / 2,
					r.CFrame.Position.Y - r.Size.Y / 2,
					r.CFrame.Position.Z - r.Size.Z / 2,
				}
			do
				T.ok(v % 4 == 0, "a tile is off the terrain grid")
			end
			deepest = math.max(deepest, r.Size.Y)
			tiles += 1
			return r.Size
		end
		local fakes: { [string]: { [string]: (...any) -> any } } = {
			Terrain = {
				Clear = function() end,
				SetMaterialColor = function() end,
				FillBlock = function() end,
				WriteVoxels = function(_, r, _, solids, amounts)
					local size = region(r)
					check(size, solids, "solids")
					check(size, amounts, "amounts")
				end,
				WriteVoxelChannels = function(_, r, _, channels)
					local size = region(r)
					wet += 1
					for _, name in { "SolidMaterial", "SolidOccupancy", "LiquidOccupancy" } do
						check(size, channels[name], name)
					end
				end,
			},
			Model = {
				GetScale = function()
					return 1
				end,
				ScaleTo = function(_, scale)
					T.ok(scale > 0.05 and scale < 60, "a plant has a silly size")
				end,
				PivotTo = function() end,
			},
		}
		for class, methods in fakes do
			for name, method in methods do
				roblox.implementMethod(class, name, method)
			end
		end

		-- The map's modules, as the script sees them in the game tree
		local drawing = {} -- what the sign faces are drawn with
		for _, name in
			{
				"Instance",
				"Vector2",
				"UDim",
				"UDim2",
				"Color3",
				"ColorSequence",
				"ColorSequenceKeypoint",
				"Enum",
			}
		do
			drawing[name] = roblox[name]
		end
		local load = T.newLoader(drawing)
		local function node(path: string): any
			return setmetatable({
				path = path,
				Clone = function()
					return node(path)
				end,
				Destroy = function() end,
			}, {
				__index = function(_, name: string)
					return { path = path .. "/" .. name .. ".luau" }
				end,
			})
		end
		local now = 0
		local env: any = {
			game = {
				GetService = function(_, name: string)
					return if name == "ReplicatedStorage"
						then { Shared = { County = node("./src/shared/County") } }
						else storage
				end,
			},
			workspace = workspace,
			task = {
				wait = function() end,
			},
			os = {
				clock = function()
					now += 0.02
					return now
				end,
			},
			require = function(item: any)
				local path = item.path
				return load(if string.find(path, "%.luau$") then path else path .. "/init.luau")
			end,
		}
		for name, value in roblox do
			env[name] = env[name] or value
		end
		local script = T.lune("luau").load(T.readFile("./tools/county.luau"), {
			debugName = "tools/county.luau",
			environment = env,
			injectGlobals = true,
		})
		local first = script()
		T.ok(string.find(first, "run again"), first)
		-- The whole ground takes minutes: try a strip across the middle, then the last few tiles
		local root = workspace:FindFirstChild("County")
		root:SetAttribute("Step", 126 * 62 + 1)
		script()
		root:SetAttribute("Step", 126 * 126 - 3)
		local answer
		for _ = 1, 400 do
			answer = script()
			if string.find(answer, "done") then
				break
			end
		end
		T.ok(string.find(answer, "done"), answer)
		T.ok(wet > 0 and tiles > 150, "ground was written")
		local parts, seen = 0, {}
		for _, folder in root:GetChildren() do
			local count = 0
			for _, item in folder:GetDescendants() do
				if item:IsA("BasePart") then
					count += 1
					local at, up, size = item.CFrame.Position, item.CFrame.UpVector, item.Size
					T.ok(
						at == at and up == up and math.min(size.X, size.Y, size.Z) > 0,
						"a broken part in " .. folder.Name
					)
				end
			end
			parts += count
			table.insert(seen, folder.Name .. " " .. count)
		end
		table.sort(seen)
		print(
			"       parts: "
				.. table.concat(seen, ", ")
				.. ("; %d in all, tallest tile %d studs"):format(parts, deepest)
		)
		-- Wherever a turn takes a car, all its wheels have a floor under them, level with the road as it is drawn
		local CELL, cells = 24, {}
		for _, item in root:FindFirstChild("Floor"):GetDescendants() do
			if item:IsA("BasePart") and item.Name ~= "Rail" then
				local reach = math.sqrt(item.Size.X ^ 2 + item.Size.Z ^ 2) / 2
				local at = item.CFrame.Position
				for x = (at.X - reach) // CELL, (at.X + reach) // CELL do
					for z = (at.Z - reach) // CELL, (at.Z + reach) // CELL do
						local id = x .. " " .. z
						cells[id] = cells[id] or {}
						table.insert(cells[id], item)
					end
				end
			end
		end
		local gaps, wheels = {}, 0
		local function wheel(name: string, x: number, y: number, z: number)
			wheels += 1
			local best = math.huge
			for _, slab in cells[x // CELL .. " " .. z // CELL] or {} do
				local up = slab.CFrame.UpVector
				local top = slab.CFrame * roblox.Vector3.new(0, slab.Size.Y / 2, 0)
				local h = top.Y - (up.X * (x - top.X) + up.Z * (z - top.Z)) / up.Y
				local rel = slab.CFrame:PointToObjectSpace(roblox.Vector3.new(x, h, z))
				if math.abs(rel.X) <= slab.Size.X / 2 and math.abs(rel.Z) <= slab.Size.Z / 2 then
					best = math.min(best, math.abs(h - y))
				end
			end
			if best > 0.8 then
				table.insert(gaps, ("%s at %d %d"):format(name, x, z))
			end
		end
		for _, t in load("./src/shared/County/init.luau").lanes().turns do
			for i = 1, #t.points - 1 do
				local a, b = t.points[i], t.points[i + 1]
				local dx, dz = b[1] - a[1], b[3] - a[3]
				local long = math.max(1e-6, math.sqrt(dx * dx + dz * dz))
				for _, f in { 0, 0.5 } do
					for side = -2.6, 2.6, 5.2 do
						wheel(
							t.from .. ">" .. t.to,
							a[1] + dx * f - dz / long * side,
							a[2] + (b[2] - a[2]) * f,
							a[3] + dz * f + dx / long * side
						)
					end
				end
			end
		end
		print(("       %d wheels on turns looked at"):format(wheels))
		T.ok(
			#gaps == 0,
			"no floor under "
				.. #gaps
				.. " wheels: "
				.. table.concat(gaps, ", ", 1, math.min(6, #gaps))
		)
		-- Every slab the wheels run on lies face up on the road surface, clear of the ground
		local County = load("./src/shared/County/init.luau")
		local Roads = load("./src/shared/County/Roads.luau")
		local data = County.load()
		local slabs, worst = 0, 0
		for _, slab in root:FindFirstChild("Floor"):GetChildren() do
			if slab.Name ~= "Rail" then
				local top = slab.CFrame * roblox.Vector3.new(0, slab.Size.Y / 2, 0)
				T.ok(slab.CFrame.UpVector.Y > 0.95, "a slab is on its side")
				T.ok(
					top.Y > data.height(top.X, top.Z),
					("a slab is under the ground: %s at %d %d"):format(slab.Name, top.X, top.Z)
				)
				-- Away from junctions, where one road's slope eases into the other's
				local hits = {}
				for _, hit in Roads.near(data.model.index, top.X, top.Z) do
					if hit.d < 70 then
						table.insert(hits, hit)
					end
				end
				local hit = hits[1]
				if
					#hits == 1
					and not hit.road.drive
					and hit.s > 170
					and hit.s < hit.road.len - 170
					and hit.d < Roads.read(hit.road, hit.road.line, hit.s)
				then
					slabs += 1
					worst = math.max(worst, math.abs(top.Y - Roads.surface(hit.road, hit.s, hit.o)))
				end
			end
		end
		print(
			("       %d slabs compared with the road, worst difference %.2f studs"):format(
				slabs,
				worst
			)
		)
		T.ok(slabs > 300 and worst < 0.15, "slabs do not match the road")
		T.ok(parts > 5000 and parts < 60000, "part count")
	end)
end
