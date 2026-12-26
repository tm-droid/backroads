--!strict
return function(T: any)
	local Shared = script.Parent.Parent.src.shared
	local County = require(Shared.County)
	local Trips = require(Shared.County.Trips)
	T.test("a trip is one smooth line from the start to the finish, on the road", function()
		local net, data = County.lanes(), County.load()
		local at: { [string]: any } = {}
		local spawns = {}
		for _, site in data.sites do
			at[site.id] = site
			if site.spawn then
				table.insert(spawns, site.id)
			end
		end
		for i, from in spawns do
			for k = 1, #data.sites, 9 do
				local to = data.sites[(k + i - 1) % #data.sites + 1].id
				if to ~= from then
					local line = Trips.path(net, from, to)
					assert(line and #line > 1, `no line from {from} to {to}`)
					local long = 0
					for n = 2, #line do
						local gap = (line[n] - line[n - 1]).Magnitude
						long += gap
						assert(
							gap < 75,
							`a jump of {math.round(gap)} studs from {from} to {to} at point {n} of {#line}`
						)
					end
					local e, s = line[#line], at[to]
					local miss = math.sqrt((e.X - s.stop.x) ^ 2 + (e.Z - s.stop.z) ^ 2)
					assert(miss < 420, `stops {math.round(miss)} studs short of {to}`)
				end
			end
		end
	end)
end
