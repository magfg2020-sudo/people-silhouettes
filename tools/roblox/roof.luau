local PITCH, OVERHANG, THICK = 35, 1.5, 0.6 -- degrees (45 at most), studs, studs

local house = game:GetService("Selection"):Get()[1]
assert(house and house:IsA("BasePart"), "Select the block of your house first")
local size, turn = house.Size, CFrame.new()
if size.X > size.Z then -- the ridge runs along the longer side
	size, turn = Vector3.new(size.Z, size.Y, size.X), CFrame.Angles(0, math.rad(90), 0)
end
local top = house.CFrame * turn * CFrame.new(0, size.Y / 2, 0)
local a, half = math.rad(PITCH), size.X / 2
local rise = half * math.tan(a)
local roof = Instance.new("Model")
roof.Name = "Roof"

local function add(class, s, cf, like)
	local p = Instance.new(class)
	p.Anchored, p.Size, p.CFrame, p.TopSurface = true, s, cf, Enum.SurfaceType.Smooth
	p.Color, p.Material = like and like.Color or Color3.fromRGB(150, 62, 44), like and like.Material or Enum.Material.RoofShingles
	p.Parent = roof
end

local length = (half + OVERHANG) / math.cos(a) + THICK * math.tan(a)
for _, side in { 0, math.pi } do
	-- the slab lies on the wall edge and reaches over the ridge by THICK * tan(PITCH)
	local ridge = top * CFrame.Angles(0, side, 0) * CFrame.new(0, rise, 0) * CFrame.Angles(0, 0, -a)
	add("Part", Vector3.new(length, THICK, size.Z + 2 * OVERHANG), ridge * CFrame.new(length / 2 - THICK * math.tan(a), THICK / 2, 0))
	for _, z in { size.Z / 2 - 0.5, 0.5 - size.Z / 2 } do -- two wedges make one triangle
		add("WedgePart", Vector3.new(1, rise, half), top * CFrame.Angles(0, side, 0) * CFrame.new(half / 2, rise / 2, z) * CFrame.Angles(0, math.rad(-90), 0), house)
	end
end
roof.Parent = workspace
