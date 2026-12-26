--!strict
return function(T: any)
	local Shared = script.Parent.Parent.src.shared
	local County = require(Shared.County)
	local Parked = require(Shared.County.Parked)
	local Roads = require(Shared.County.Roads)
	T.test(
		"parked cars stand clear of lanes, junctions, buildings, stops and each other",
		function()
			local data = County.load()
			local cars = Parked.list(data)
			assert(#cars > 70 and #cars < 260, `{#cars} parked cars`)
			local index = Roads.index(data.roads, 60)
			local kerb = 0
			for i, c in cars do
				local px, pz = -c.hz, c.hx
				for _, corner in { { 1, 1 }, { 1, -1 }, { -1, 1 }, { -1, -1 } } do
					local a, b = corner[1] * Parked.LONG / 2, corner[2] * Parked.WIDE / 2
					local x, z = c.x + c.hx * a + px * b, c.z + c.hz * a + pz * b
					for _, hit in Roads.near(index, x, z) do
						local over = math.abs(hit.o) - Roads.read(hit.road, hit.road.line, hit.s)
						assert(
							over > 0,
							`car {i} at {c.x}, {c.z} is {-over} studs into a lane of {hit.road.id}`
						)
					end
					for _, site in data.sites do
						for _, h in site.buildings do
							local dx, dz = x - h.x, z - h.z
							local deep = math.abs(dx * h.fx + dz * h.fz)
							local wide = math.abs(dx * -h.fz + dz * h.fx)
							assert(
								h.kind == "gas_canopy" or deep > h.d / 2 or wide > h.w / 2,
								`car {i} is inside {h.kind} of {site.id}`
							)
						end
					end
				end
				for _, site in data.sites do
					local far = math.sqrt((site.stop.x - c.x) ^ 2 + (site.stop.z - c.z) ^ 2)
					assert(far > 20, `car {i} blocks the stop of {site.id}`)
				end
				for k = i + 1, #cars do
					local d = cars[k]
					local dx, dz = d.x - c.x, d.z - c.z
					local along, side = math.abs(dx * c.hx + dz * c.hz), math.abs(dx * px + dz * pz)
					assert(along > 18 or side > 6.8, `cars {i} and {k} touch`)
				end
				local up = c.y - data.height(c.x, c.z)
				if math.abs(up) < 0.02 then
					kerb += 1
				end
				assert(math.abs(up) < 1.2, `car {i} at {c.x}, {c.z} is {up} studs off the ground`)
			end
			print("parked cars", #cars)
		end
	)
end
