--!strict
return function(T: any)
	local Shared = script.Parent.Parent.src.shared
	local Pass = require(Shared.County.Pass)
	local STUD = 0.28
	local bus, facing = Vector3.new(0, 0, 0), Vector3.new(0, 0, 1)
	-- A driver starting `away` metres from the bus at a steady speed in m/s; how often is that a ticket in 11 seconds?
	local function drive(away: number, speed: number, across: number?, braking: number?): number
		local z = away / STUD
		local v = -speed / STUD * math.sign(away)
		local function now(): { any }
			return {
				{
					key = "me",
					position = Vector3.new((across or 3.6) / STUD, 0, z),
					velocity = Vector3.new(0, 0, v),
				},
			}
		end
		local stop, n = Pass.new(bus, facing, now(), braking), 0
		for _ = 1, 110 do
			z += v * 0.1
			n += #Pass.step(stop, bus, facing, now())
		end
		return n
	end
	T.test("driving past a standing school bus is one ticket, from both sides", function()
		assert(drive(100, 20) == 1, "45 mph from in front")
		assert(drive(-100, 20) == 1, "45 mph from behind")
		assert(drive(40, 9) == 1, "20 mph in town")
	end)
	T.test("nobody pays who could not have stopped", function()
		assert(drive(14, 20) == 0, "50 studs off at 45 mph")
		assert(drive(-14, 20) == 0, "the same from behind")
		assert(drive(40, 25) == 0, "40 m off at 55 mph")
		-- 60 m is enough at 35 mph on a dry road, and far too little on snow
		assert(drive(60, 15.6) == 1, "dry")
		assert(drive(60, 15.6, nil, 2.2) == 0, "snow")
	end)
	T.test("standing still, creeping and other roads are free", function()
		assert(drive(30, 0) == 0, "parked")
		assert(drive(8, 1) == 0, "creeping past")
		assert(drive(100, 20, 14) == 0, "a road beside it")
	end)
	T.test("going back and forth in one stop is still one ticket", function()
		local function at(z: number, v: number): { any }
			return {
				{ key = "me", position = Vector3.new(12, 0, z), velocity = Vector3.new(0, 0, v) },
			}
		end
		local stop, n = Pass.new(bus, facing, at(300, 0)), 0
		for k = 0, 5 do
			local way = if k % 2 == 0 then -1 else 1
			for z = -100, 100, 10 do
				n += #Pass.step(stop, bus, facing, at(z * way, 30 * way))
			end
		end
		assert(n == 1, `{n} tickets`)
	end)
end
