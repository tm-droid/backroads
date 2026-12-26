--!strict
-- The map's rules: roads fit to drive, ground that meets them, clear views, and places you can get to.
return function(T: any)
	local load = T.newLoader()
	local base = "./src/shared/County/"
	local County = load(base .. "init.luau")
	local Classes, Junctions, Land =
		load(base .. "Classes.luau"), load(base .. "Junctions.luau"), load(base .. "Land.luau")
	local Lanes, Roads, Sites, Terrain =
		load(base .. "Lanes.luau"),
		load(base .. "Roads.luau"),
		load(base .. "Sites.luau"),
		load(base .. "Terrain.luau")
	local data = County.load()
	local scenery, signs, net = County.scenery(), County.signs(), County.lanes()

	-- Collects failures so one run shows them all.
	local function report(list: { string }, limit: number?)
		if #list > 0 then
			error(
				("%d problems: %s"):format(
					#list,
					table.concat(list, "; ", 1, math.min(#list, limit or 6))
				),
				3
			)
		end
	end
	-- Width of the loose or raised edge outside the tarmac
	local function loose(hit: any): number
		local r = hit.road
		return if hit.o >= 0
			then Roads.read(r, r.rr, hit.s) - Roads.read(r, r.pr, hit.s)
			else Roads.read(r, r.rl, hit.s) - Roads.read(r, r.pl, hit.s)
	end
	-- The ground as Roblox draws it: straight lines between the middles of 4-stud cells.
	local known: { [number]: number } = {}
	local function cell(i: number, j: number): number
		local key = i * 16384 + j
		local h = known[key]
		if not h then
			h = data.height(i * 4 + 2, j * 4 + 2)
			known[key] = h
		end
		return h
	end
	local function drawn(x: number, z: number): number
		local a, b = (x - 2) / 4, (z - 2) / 4
		local i, j = a // 1, b // 1
		local f, g = a - i, b - j
		return (cell(i, j) * (1 - f) + cell(i + 1, j) * f) * (1 - g)
			+ (cell(i, j + 1) * (1 - f) + cell(i + 1, j + 1) * f) * g
	end

	T.test("traffic keeps its wheels on the road through every junction", function()
		local bad, worst = {}, 0
		for _, turn in net.turns do
			for i = 1, #turn.points - 1 do
				local a, b = turn.points[i], turn.points[i + 1]
				for k = 0, 1 do
					local x, z = a[1] + (b[1] - a[1]) * k / 2, a[3] + (b[3] - a[3]) * k / 2
					local y = a[2] + (b[2] - a[2]) * k / 2
					-- The ground lies a little under the tarmac
					local gap = y - Terrain.height(data.model, x, z) - Terrain.GAP
					-- In the rounded corners the tarmac bridges lower ground
					for _, leg in data.legs do
						local ids = turn.from .. " " .. turn.to
						if
							string.find(ids, leg.road.id, 1, true)
							and string.find(ids, leg.major.id, 1, true)
						then
							local over = y - Junctions.height(leg, x, z)
							if math.abs(over) < math.abs(gap) then
								gap = over
							end
						end
					end
					worst = math.max(worst, math.abs(gap))
					if math.abs(gap) > 0.7 then
						table.insert(
							bad,
							("%s to %s, %s: %.1f at %d %d"):format(
								turn.from,
								turn.to,
								turn.kind,
								gap,
								x,
								z
							)
						)
						break
					end
				end
			end
		end
		print(("    worst %.2f studs"):format(worst))
		report(bad, 60)
	end)
	T.test("no guide rail stands across a driveway or a side road", function()
		local shut = {}
		for _, rail in scenery.rails do
			local r
			for _, road in data.roads do
				r = if road.id == rail.road then road else r
			end
			local function check(what: string, x: number, z: number, half: number)
				local s, o = Roads.project(r, x, z)
				if
					math.abs(o) < 60
					and o * rail.side > 0
					and s > rail.a - half
					and s < rail.b + half
				then
					table.insert(
						shut,
						("%s by a rail on %s from %d to %d (at %d)"):format(
							what,
							r.id,
							rail.a,
							rail.b,
							s
						)
					)
				end
			end
			for _, site in data.sites do
				for _, d in site.drives do
					local x, z = Sites.at(site, d.u, 0)
					check(site.id, x, z, d.half)
				end
			end
			for _, road in data.roads do
				if road ~= r then
					check(road.id, road.x[1], road.z[1], 10)
					check(road.id, road.x[road.n], road.z[road.n], 10)
				end
			end
		end
		report(shut, 12)
	end)
	T.test("every id is used once", function()
		local seen: { [string]: boolean }, twice = {}, {}
		for _, list in { data.roads, data.drives, data.sites, signs, net.lanes } do
			for _, item in list do
				if seen[item.id] then
					table.insert(twice, item.id)
				end
				seen[item.id] = true
			end
		end
		local addresses: { [string]: boolean } = {}
		for _, site in data.sites do
			if addresses[site.address] then
				table.insert(twice, site.address)
			end
			addresses[site.address] = true
			T.ok(site.area ~= "" and site.serves ~= "", site.id .. " has no area or use")
		end
		report(twice)
	end)

	T.test("the road network is about the planned size", function()
		local total, by, homes = 0, {} :: { [string]: number }, 0
		for _, site in data.sites do
			homes += if site.serves == "home" then 1 else 0
		end
		for _, r in data.roads do
			for i, p in r.parts do
				local stop = if r.parts[i + 1] then r.parts[i + 1].s else r.len
				by[p.class] = (by[p.class] or 0) + stop - p.s
			end
			total += r.len
		end
		for class, len in by do
			print(("       %-8s %5d studs  %.2f km"):format(class, len, len * 0.28 / 1000))
		end
		print(
			("       all      %5d studs  %.2f km; %d places, %d homes"):format(
				total,
				total * 0.28 / 1000,
				#data.sites,
				homes
			)
		)
		T.ok(total * 0.28 / 1000 > 8 and total * 0.28 / 1000 < 13.2, "road length")
	end)

	T.test("no road is steeper than its class allows", function()
		local bad = {}
		for _, list in { data.roads, data.drives } do
			for _, r in list do
				local worst, at = 0, 0
				for i = 2, r.n do
					local s = (i - 1) * r.ds
					local over = math.abs(r.y[i] - r.y[i - 1])
						/ r.ds
						/ Classes.list[Roads.part(r, s).class].grade
					if over > worst then
						worst, at = over, s
					end
				end
				if worst > 1 then
					table.insert(bad, ("%s x%.2f at %d"):format(r.id, worst, at))
				end
			end
		end
		report(bad)
	end)

	T.test("no bend is too tight for its limit and banking", function()
		local bad = {}
		for _, r in data.roads do
			for i = 1, r.n do
				local s = (i - 1) * r.ds
				local v = Roads.pace(r, s)
				local pull = (v * Classes.MPH) ^ 2 * r.k[i] / Classes.GRAVITY -- right positive, like the banking
				local grip = math.abs(pull - r.bank[i])
				if grip > Classes.sideGrip(v) then
					table.insert(
						bad,
						("%s at %d needs %.3f, has %.3f"):format(r.id, s, grip, Classes.sideGrip(v))
					)
					break
				end
			end
		end
		report(bad)
	end)

	T.test("roads bend and tilt smoothly, and hilltops are gentle enough to see over", function()
		local bad = {}
		for _, r in data.roads do
			for i = 2, r.n - 1 do
				local s = (i - 1) * r.ds
				local bump = math.abs(r.y[i + 1] - 2 * r.y[i] + r.y[i - 1]) / r.ds ^ 2
				local turn = math.abs(r.hx[i] * r.hz[i + 1] - r.hz[i] * r.hx[i + 1]) / r.ds
				if bump > Classes.maxBend(Roads.pace(r, s)) * 1.02 then
					table.insert(
						bad,
						("%s hump at %d x%.2f"):format(
							r.id,
							s,
							bump / Classes.maxBend(Roads.pace(r, s))
						)
					)
					break
				elseif turn > 1 / 190 then
					table.insert(bad, ("%s kink at %d"):format(r.id, s))
					break
				elseif math.abs(r.bank[i + 1] - r.bank[i]) / r.ds > 0.0014 then
					table.insert(bad, ("%s tilts too fast at %d"):format(r.id, s))
					break
				end
			end
		end
		report(bad)
	end)

	T.test("the drawn ground stays under every road, and close below its edges", function()
		local bad, low = {}, 0
		for _, list in { data.roads, data.drives } do
			for _, r in list do
				for s = if r.first then 24 else 0, r.len - (if r.last then 24 else 0), 9.7 do
					if
						not Terrain.onSpan(r, s)
						and not (Terrain.onSpan(r, s - 6) or Terrain.onSpan(r, s + 6))
					then
						local left, right = Roads.read(r, r.pl, s), Roads.read(r, r.pr, s)
						for k = 0, 6 do
							local o = -left + (left + right) * k / 6
							local x, z = Roads.point(r, s, o)
							local gap = Roads.surface(r, s, o) - drawn(x, z)
							if gap < 0.1 then
								table.insert(
									bad,
									("%s at %d, %d across: ground %.2f above"):format(
										r.id,
										s,
										o,
										-gap
									)
								)
								break
							end
						end
						for side = -1, 1, 2 do
							local edge = Roads.read(r, if side > 0 then r.rr else r.rl, s)
							local x, z = Roads.point(r, s, side * (edge + 1))
							local open = Roads.surface(r, s, side * edge) - drawn(x, z)
							-- where a driveway or side road carries on, there is no open edge
							for _, hit in Roads.near(data.model.index, x, z) do
								open = if hit.road ~= r and Terrain.past(hit) < 0 then 0 else open
							end
							low = math.max(low, open)
							if open > 2.6 then
								table.insert(
									bad,
									("%s at %d: %.2f drop at the edge"):format(r.id, s, open)
								)
							end
						end
					end
				end
			end
		end
		print(
			("       deepest drop at an edge %.2f studs (the mesh edge turns down 2.3 below its gravel)"):format(
				low
			)
		)
		report(bad)
	end)

	T.test("the drawn ground stays under every junction, right into its corners", function()
		local bad = {}
		for _, list in { data.legs, data.mouths } do
			for _, leg in list do
				local worst, wx, wz = 0.1, 0, 0
				for _, arc in { leg.right, leg.left } do
					for i = 1, #arc - 1 do
						for part = 0, 1, 0.25 do
							local px = arc[i][1] + (arc[i + 1][1] - arc[i][1]) * part
							local pz = arc[i][2] + (arc[i + 1][2] - arc[i][2]) * part
							local s = Roads.project(leg.road, px, pz)
							local cx, cz = Roads.point(leg.road, s, 0)
							for f = 0.2, 1, 0.2 do
								local x, z = cx + (px - cx) * f, cz + (pz - cz) * f
								local gap = Junctions.height(leg, x, z) - drawn(x, z)
								if gap < worst then
									worst, wx, wz = gap, x, z
								end
							end
						end
					end
				end
				if worst < 0.1 then
					table.insert(
						bad,
						("%s at %s: ground %.2f above at %d, %d"):format(
							leg.road.id,
							leg.major.id,
							-worst,
							wx,
							wz
						)
					)
				end
			end
		end
		report(bad, 60)
	end)

	T.test("roads only meet at junctions, ramps and bridges", function()
		local bad = {}
		local all = table.clone(data.roads)
		table.move(data.drives, 1, #data.drives, #all + 1, all)
		local mouths: { [string]: { any } } = {}
		for _, list in { data.legs, data.mouths } do
			for _, leg in list do
				mouths[leg.road.id] = mouths[leg.road.id] or {}
				table.insert(mouths[leg.road.id], leg)
			end
		end
		-- A point of road `r` may lie on `other` only inside a mouth that joins the two, or that both share
		local function allowed(r: any, s: number, other: any): boolean
			for _, leg in mouths[r.id] or {} do
				local t = if leg.start then s else r.len - s
				if t < leg.trim + 6 then
					if leg.major == other then
						return true
					end
					for _, two in mouths[other.id] or {} do
						if two.major == leg.major and math.abs(two.tie.s - leg.tie.s) < 60 then
							return true
						end
					end
				end
			end
			for _, tie in { r.first, r.last } do
				if tie.kind == "merge" and tie.road == other then
					return true
				end
			end
			return false
		end
		local crossings = 0
		for _, r in all do
			for i = 1, r.n, 2 do
				local s = (i - 1) * r.ds
				for _, hit in Roads.near(data.model.index, r.x[i], r.z[i]) do
					local other = hit.road
					if
						other ~= r
						and hit.d
							< Roads.read(other, if hit.o >= 0 then other.pr else other.pl, hit.s)
					then
						local bridge = Terrain.onSpan(r, s) or Terrain.onSpan(other, hit.s)
						if bridge then
							crossings += 1
							if
								math.abs(Roads.read(r, r.y, s) - Roads.read(other, other.y, hit.s))
								< 20
							then
								table.insert(bad, r.id .. " has no headroom at " .. other.id)
							end
						elseif not allowed(r, s, other) and not allowed(other, hit.s, r) then
							table.insert(bad, ("%s runs over %s at %d"):format(r.id, other.id, s))
							break
						end
					end
				end
			end
		end
		T.ok(crossings > 0, "the overpass was checked")
		report(bad)
	end)

	T.test("bridges clear the water and reach both banks", function()
		local bad, count = {}, 0
		for _, r in data.roads do
			for s = 0, r.len, 4 do
				local x, z = Roads.at(r, s)
				local level = data.water(x, z)
				if level and Land.natural(x, z) < level then
					count += 1
					if not Terrain.onSpan(r, s) then
						table.insert(bad, ("%s is in the water at %d"):format(r.id, s))
						break
					elseif Roads.read(r, r.y, s) < level + 11 then
						table.insert(bad, ("%s is too low over the water at %d"):format(r.id, s))
						break
					end
				end
			end
		end
		T.ok(count > 50, "some bridges were checked")
		report(bad)
	end)

	T.test(
		"no building, yard or scenery stands on a road or blocks the view at a junction",
		function()
			local bad = {}
			local function check(name: string, x: number, z: number, gap: number)
				for _, hit in Roads.near(data.model.index, x, z) do
					if Terrain.past(hit) < gap then
						table.insert(bad, ("%s on %s at %d, %d"):format(name, hit.road.id, x, z))
					end
				end
				if Junctions.inZone(data.zones, x, z, 0) then
					table.insert(bad, ("%s in a clear view at %d, %d"):format(name, x, z))
				end
			end
			for _, site in data.sites do
				if site.problem then
					table.insert(bad, site.id .. " " .. site.problem)
				end
				for _, b in site.buildings do
					for _, q in
						{
							{ -1, -1 },
							{ -1, 0 },
							{ -1, 1 },
							{ 0, -1 },
							{ 0, 1 },
							{ 1, -1 },
							{ 1, 0 },
							{ 1, 1 },
						}
					do
						check(
							site.id .. " " .. b.kind,
							b.x + b.fx * q[1] * b.d / 2 - b.fz * q[2] * b.w / 2,
							b.z + b.fz * q[1] * b.d / 2 + b.fx * q[2] * b.w / 2,
							0
						)
					end
				end
			end
			for name, gap in
				{ trees = 3.5, bushes = 3, rocks = 5, bales = 5, mailboxes = 1 } :: { [string]: number }
			do
				for _, item in scenery[name] do
					check(name, item.x, item.z, gap)
				end
			end
			for _, line in scenery.lines do
				for i, p in line.points do
					check(line.kind, p[1], p[2], 3)
					local q = line.points[i + 1]
					if q then
						check(line.kind, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2, 3)
					end
				end
			end
			-- Poles and lamps may stand on a pavement, never on tarmac or in a driveway
			for _, name in { "poles", "lamps" } do
				for _, p in scenery[name] do
					for _, hit in Roads.near(data.model.index, p.x, p.z) do
						if Terrain.past(hit) + loose(hit) < 1.5 then
							table.insert(bad, name .. " on " .. hit.road.id)
						end
					end
					if Junctions.inZone(data.zones, p.x, p.z, 0) then
						table.insert(bad, name .. " in a clear view")
					end
				end
			end
			for _, sign in signs do
				for _, hit in Roads.near(data.model.index, sign.x, sign.z) do
					if sign.kind ~= "closed" and Terrain.past(hit) + loose(hit) < 1.2 then
						table.insert(bad, ("%s '%s' on %s"):format(sign.id, sign.text, hit.road.id))
					end
				end
			end
			report(bad)
		end
	)

	T.test("a driver waiting at a junction can see over the ground, both ways", function()
		local bad = {}
		for _, leg in data.legs do
			local ex, ez = leg.zone.eye[1], leg.zone.eye[2]
			local ey = Junctions.height(leg, ex, ez) + Classes.EYE
			local major, s0 = leg.major, leg.tie.s
			local far = Classes.sightDistance(Roads.part(major, s0).limit)
			for way = -1, 1, 2 do
				for part = 1, 4 do
					local s = s0 + way * far * part / 4
					if s > 0 and s < major.len then
						local x, z, _, _, y = Roads.at(major, s)
						local len = math.sqrt((x - ex) ^ 2 + (z - ez) ^ 2)
						for d = 6, len - 6, 7 do
							local f = d / len
							local px, pz = ex + (x - ex) * f, ez + (z - ez) * f
							local top = drawn(px, pz)
							for _, hit in Roads.near(data.model.index, px, pz) do
								if
									Terrain.past(hit) < 0
									and (hit.road == major or not Terrain.onSpan(major, hit.s))
								then
									top = math.max(top, Roads.surface(hit.road, hit.s, hit.o))
								end
							end
							local over = top - (ey + (y + Classes.EYE - ey) * f)
							if over > 0 then
								table.insert(
									bad,
									("%s looking %d along %s: ground %.1f too high %d from the middle"):format(
										leg.road.id,
										s - s0,
										major.id,
										over,
										select(
											2,
											Roads.project(
												major,
												ex + (x - ex) * f,
												ez + (z - ez) * f
											)
										)
									)
								)
								break
							end
						end
					end
				end
			end
		end
		report(bad, 60)
	end)

	T.test("every place can be driven to from every spawn, and back", function()
		local bad, spawns, farthest = {}, 0, 0
		for _, site in data.sites do
			if site.spawn then
				spawns += 1
				T.ok(#site.spots >= 2, site.id .. " has room to spawn")
				local time = Lanes.from(net, site.id)
				for _, other in data.sites do
					local t = time["@" .. other.id]
					if t then
						farthest = math.max(farthest, t)
					else
						table.insert(bad, site.id .. " to " .. other.id)
					end
				end
			end
		end
		for _, site in data.sites do
			if site.serves ~= "home" and not Lanes.from(net, site.id)["@green"] then
				table.insert(bad, site.id .. " has no way back to town")
			end
		end
		local time, far = Lanes.route(net, "green", "launch")
		print(
			("       %d spawns; the farthest place is %d s away at the limit; green to lake %d s, %.1f km"):format(
				spawns,
				farthest,
				time,
				far * 0.28 / 1000
			)
		)
		T.ok(spawns >= 6, "spawns")
		report(bad)
	end)

	T.test("vehicles stop clear of buildings, on a road, driveway or yard", function()
		local bad = {}
		for _, site in data.sites do
			local places = table.clone(site.spots)
			table.insert(places, site.stop)
			for _, spot in places do
				local on = false
				for _, hit in Roads.near(data.model.index, spot.x, spot.z) do
					on = on or Terrain.past(hit) < 0
				end
				local u, v = Sites.locate(site, spot.x, spot.z)
				for _, pad in site.pads do
					on = on or u > pad.u0 and u < pad.u1 and v > pad.v0 and v < pad.v1
				end
				if not on then
					table.insert(bad, site.id .. " stop is on the grass")
				end
				if math.abs(spot.hx ^ 2 + spot.hz ^ 2 - 1) > 0.01 then
					table.insert(bad, site.id .. " stop has no direction")
				end
				for _, b in site.buildings do
					local dx, dz = spot.x - b.x, spot.z - b.z
					local across, deep =
						math.abs(dx * -b.fz + dz * b.fx), math.abs(dx * b.fx + dz * b.fz)
					if across < b.w / 2 + 3 and deep < b.d / 2 + 3 and b.kind ~= "gas_canopy" then
						table.insert(bad, site.id .. " stop is inside " .. b.kind)
					end
				end
			end
		end
		report(bad)
	end)

	T.test("no guide rail stands across another road", function()
		local bad = {}
		for _, rail in scenery.rails do
			local r = data.byId[rail.road]
			for s = rail.a, rail.b, 4 do
				local edge = Roads.read(r, if rail.side > 0 then r.pr else r.pl, s)
				local x, z = Roads.point(r, s, rail.side * (edge + 2.7))
				for _, hit in Roads.near(data.model.index, x, z) do
					if hit.road ~= r and Terrain.past(hit) < 0 then
						table.insert(bad, `{r.id} at {s // 1} on {hit.road.id}`)
						break
					end
				end
			end
		end
		report(bad)
	end)
	T.test(
		"signs match the road: a stop sign or signal on every joining road, and true limits",
		function()
			local bad = {}
			for _, leg in data.legs do
				local ramp = leg.road.parts[1].class == "ramp"
				if not (ramp and leg.start) then
					local found = false
					for _, sign in signs do
						if
							sign.road == leg.road.id
							and sign.kind
								== (if leg.road.control == "signal" then "signal" else "stop")
						then
							local t = if leg.start then sign.s else leg.road.len - sign.s
							found = found or t < leg.stop + 45
						end
					end
					if not found then
						table.insert(
							bad,
							leg.road.id .. " joins " .. leg.major.id .. " without one"
						)
					end
				end
			end
			local speeds = 0
			for _, sign in signs do
				if sign.kind == "speed" then
					speeds += 1
					if tonumber(sign.text) ~= Roads.part(data.byId[sign.road], sign.s).limit then
						table.insert(bad, sign.id .. " shows the wrong limit")
					end
				end
			end
			T.ok(speeds > 25, "speed signs")
			report(bad)
		end
	)

	T.test("traffic lanes run on the tarmac and their turns join up", function()
		local bad, by = {}, {}
		for _, lane in net.lanes do
			by[lane.id] = lane
			local r = data.byId[lane.road]
			for s = 0, r.len, 40 do
				local o = net.offset(lane, s)
				if o < -Roads.read(r, r.line, s) or o > Roads.read(r, r.line, s) then
					table.insert(bad, lane.id .. " leaves the road")
					break
				end
			end
		end
		for _, turn in net.turns do
			local a, b = by[turn.from], by[turn.to]
			local x1, _, z1 = net.point(a, turn.exit)
			local x2, _, z2 = net.point(b, turn.enter)
			local p, q = turn.points[1], turn.points[#turn.points]
			if
				math.abs(p[1] - x1)
					+ math.abs(p[3] - z1)
					+ math.abs(q[1] - x2)
					+ math.abs(q[3] - z2)
				> 0.1
			then
				table.insert(bad, turn.from .. " to " .. turn.to)
			end
		end
		report(bad)
	end)

	T.test("the same map comes out every time", function()
		local again = T.newLoader()(base .. "init.luau")
		local other, things = again.load(), again.scenery()
		T.eq(#other.sites, #data.sites, "sites")
		T.eq(#things.trees, #scenery.trees, "trees")
		for i = 1, #scenery.trees, 97 do
			T.eq(things.trees[i].x, scenery.trees[i].x, "tree")
		end
		for i = 1, 40 do
			local x, z = -3900 + i * 190.3, 3800 - i * 177.7
			T.eq(other.height(x, z), data.height(x, z), "height")
		end
	end)

	T.test("every mesh is under Roblox's 20,000 triangles", function()
		local folder = (string.gsub(T.temp, "/$", "")) .. "/backroads-county"
		T.writeDir(folder)
		for name, body in load("./models/county_export.luau")(load, false) do
			T.writeFile(folder .. "/" .. name, body)
		end
		local made = T.run("python3", { "models/county_roads.py", folder, folder })
		T.ok(made.ok, made.stderr)
		print("       " .. string.gsub(made.stdout, "\n.*", ""))
		local serde = T.lune("serde")
		local most, count = 0, 0
		for _, part in { "nw", "ne", "sw", "se" } do
			for _, mesh in serde.decode("json", T.readFile(folder .. "/county_" .. part .. ".json")) do
				local tris = #mesh.f / 12
				most = math.max(most, tris)
				count += 1
				T.ok(tris > 0 and tris < 20000, mesh.name .. " has " .. tris)
				T.ok(
					#mesh.v == #mesh.n and #mesh.v / 3 == #mesh.c and #mesh.u / 2 == #mesh.c,
					mesh.name .. " lists do not match"
				)
				for k = 1, #mesh.f, 997 do
					T.ok(mesh.f[k] < #mesh.c, mesh.name .. " points past its end")
				end
			end
		end
		T.ok(count > 50, "meshes were made")
	end)
end
