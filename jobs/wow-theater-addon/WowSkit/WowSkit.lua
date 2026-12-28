-- 상황극 촬영기: 게임 안 모델 화면(ModelScene)에서 배우들이 대본대로 연기한다.
-- /연극          초록 배경으로 연기 (녹화용)
-- /연극 게임     지금 보는 게임 화면 위에서 연기
-- /연극 점검     배우 세 명을 세워 놓고 확인
-- /연극 단체     새해 인사 출연진 25명 단체사진 (자홍 배경)
-- /연극 정지     멈춤 (ESC 도 됨)
-- /연극 전사 내캐릭 | 경비병
local ANIM = { stand = 0, death = 1, walk = 4, dead = 6, rise = 7, wound = 8, crit = 10, punch = 16, atk1 = 17, atk2 = 18, ready1 = 26, readyU = 25,
  cast = 53, omni = 54, bow = 66, wave = 67, cheer = 68, laugh = 70, roar = 74, cry = 77, beg = 79, shout = 81, sit = 97, eat = 61, talk = 60 }
local PRIEST, GUARD, HOGGER = 1495, 3167, 384
local FOV = math.rad(33)
local DB
local root, scene, bg, note, playing, clock, qi, prepared, mode
local actor = {}

local function say(m) print("|cffffd100[상황극]|r " .. m) end

-- 무대 좌표: x = 오른쪽(+), d = 화면 안쪽(+), 방향 0 = 카메라 쪽, 90 = 오른쪽
local function put(a, x, d, deg, z)
  local r = math.rad(deg)
  a.obj:SetPosition(d / a.scale, -x / a.scale, (z or 0) / a.scale)
  a.obj:SetYaw(math.atan2(-math.sin(r), -math.cos(r)))
end
local function lookAt(px, pd, pz, tx, td, tz, fov)
  local fx, fy, fz = td - pd, -(tx - px), tz - pz
  local n = math.sqrt(fx * fx + fy * fy + fz * fz); fx, fy, fz = fx / n, fy / n, fz / n
  scene:SetCameraPosition(pd, -px, pz)
  scene:SetCameraOrientationByYawPitchRoll(math.atan2(fy, fx), math.asin(-fz), 0)
  scene:SetCameraFieldOfView(fov or FOV)
end
local function act(a, name, speed) if a.obj:IsLoaded() then a.obj:SetAnimation(ANIM[name] or 0, nil, speed or 1, 0) end end

-- 움직임: {초, x, d, 방향}
local MOVE = {
  W = { {0,-3.4,-.25,90},{3.96,2.2,-.25,90},{4,6,0,90},{16.99,6,0,90},{18.49,6,0,90},{18.5,.9,1,0},{19.3,.9,1,0},{21,.9,1,50},{24,.9,1,60} },
  P = { {0,.9,1,-45},{1.2,.9,1,-40},{2.9,.9,1,35},{3.96,.9,1,50},{4,.9,1,0},{9.16,.9,1,0},{9.2,1.4,.42,-52},{11.96,1.4,.42,-52},{12,.9,1,30},{16.96,.9,1,30},{17,4,.4,80},{18.46,4,.4,80},{18.5,-3.4,-.25,90},{24,6.0,-.25,90} },
  H = { {0,60,30,0},{5.56,60,30,0},{5.6,8.0,.1,-90},{13.96,8.0,.1,-90},{14,60,30,0},{18.46,60,30,0},{18.5,3.2,7,-20},{22,2.1,3.6,-20},{24,1.9,3.0,-20} },
}
-- 카메라: {초, 위치x,d,z, 보는곳x,d,z}
local CAM = {
  {0,-.2,-10.2,2, 0,0,1.25},{3.96,.3,-9.6,2, .45,0,1.25},
  {4,.9,-3.6,1.65, .9,1,1.55},{5.56,.9,-2.6,1.65, .9,1,1.6},
  {5.6,6.9,-11.6,2.3, 7,0,1.4},{9.16,6.9,-10.2,2.0, 7,0,1.4},
  {9.2,-4.6,-1.3,1.4, 7,1,1.5},{11.96,-4.2,-1.25,1.35, 7,1,1.5},
  {12,6.7,-11,1.9, 6.9,0,1.3},{13.96,6.4,-9.4,1.5, 6.6,0,1.1},
  {14,6.4,-4.4,6.6, 6.4,0,.1},{16.96,6.4,-3.9,6.0, 6.4,0,.1},
  {17,5.2,-12,2.2, 5.2,0,1.3},{18.46,5.2,-11,2.0, 5.2,0,1.3},
  {18.5,.2,-10.2,2, .3,0,1.3},{24,.5,-9.2,2, .7,0,1.3},
}
-- 동작 순서표: {초, 배우, 동작, 빠르기}
local CUE = {
  {0,"W","walk"},{0,"P","stand"},{.3,"P","wave"},{1.9,"P","wave"},{3.6,"P","stand"},
  {5.6,"W","ready1"},{5.6,"H","readyU"},{5.9,"W","atk1"},{6.9,"W","ready1"},{6.6,"H","punch"},{7.1,"W","wound"},{7.7,"H","readyU"},{7.8,"W","ready1"},{7.9,"H","punch"},{8.35,"W","crit"},{9.0,"H","readyU"},{9.1,"W","ready1"},
  {9.2,"P","sit"},{9.9,"H","punch"},{10.4,"W","wound"},{11,"H","readyU"},{11.2,"W","ready1"},
  {11.7,"H","punch"},{12.1,"W","death"},{12.6,"H","roar"},{12,"P","stand"},
  {17,"P","cast"},{17,"W","rise"},{18.5,"W","beg"},{18.5,"P","walk"},{18.5,"H","walk",.8},{20.3,"W","wave"},{22,"W","cry"},{22,"H","roar"},
}
table.sort(CUE, function(a, b) return a[1] < b[1] end)
local LAST = 24

local function lerpKeys(keys, t, n)
  local a = keys[1]
  for i = 2, #keys do
    local b = keys[i]
    if t < b[1] then
      local k = math.max(0, (t - a[1]) / (b[1] - a[1])); local r = {}
      for j = 2, n do r[j - 1] = a[j] + (b[j] - a[j]) * k end
      return unpack(r)
    end
    a = b
  end
  return unpack(a, 2, n)
end

local function stop()
  playing = nil
  if root then root:Hide() end
  UIParent:SetAlpha(1)
end

local function newActor(key, scale)
  local o = scene:CreateActor(nil, "ModelSceneActorTemplate"); o:SetUseCenterForOrigin(false, false, false)
  actor[key] = { obj = o, scale = scale }
end

local function loadModels()
  if DB.warrior == "guard" then actor.W.obj:SetModelByCreatureDisplayID(GUARD) else actor.W.obj:SetModelByUnit("player", false, true) end
  actor.P.obj:SetModelByCreatureDisplayID(PRIEST); actor.H.obj:SetModelByCreatureDisplayID(HOGGER)
  for _, a in pairs(actor) do
    if a.obj.SetRequestedScale then a.obj:SetRequestedScale(a.scale) end
    a.obj:SetScale(a.scale); a.obj:Show()
  end
end

local function build()
  root = CreateFrame("Frame", "WowSkitRoot", nil); root:SetAllPoints(WorldFrame); root:SetFrameStrata("TOOLTIP"); root:EnableMouse(true); root:EnableKeyboard(true); root:Hide()
  root:SetScript("OnKeyDown", function(_, key) if key == "ESCAPE" then stop() end end)
  bg = root:CreateTexture(nil, "BACKGROUND"); bg:SetAllPoints(); bg:SetColorTexture(0, 1, 0, 1)
  scene = CreateFrame("ModelScene", nil, root); scene:SetAllPoints()
  scene:SetCameraNearClip(.1); scene:SetCameraFarClip(200)
  scene:SetLightVisible(true); scene:SetLightDirection(.55, -.45, -.75); scene:SetLightAmbientColor(.72, .72, .74); scene:SetLightDiffuseColor(1, .96, .86)
  note = root:CreateFontString(nil, "OVERLAY"); note:SetFont(STANDARD_TEXT_FONT, 42, "OUTLINE"); note:SetPoint("CENTER")
  newActor("W", 1); newActor("P", 1); newActor("H", 1.3)
  root:SetScript("OnUpdate", function(_, dt)
    if not playing then return end
    clock = clock + dt
    if playing == "wait" then
      local ok = true; for _, a in pairs(actor) do ok = ok and a.obj:IsLoaded() end
      if (ok and clock > 1.5) or clock > 12 then playing = "count"; clock = 0; if not ok then say("일부 배우를 불러오지 못했습니다.") end end
      return
    end
    if playing == "count" then
      note:SetText(clock < 3 and tostring(3 - math.floor(clock)) or ""); lookAt(lerpKeys(CAM, 0, 7))
      for k, a in pairs(actor) do put(a, lerpKeys(MOVE[k], 0, 4)) end
      if clock > 3.6 then playing = "run"; clock = 0; qi = 1 end
      return
    end
    if playing == "check" or playing == "group" then return end
    lookAt(lerpKeys(CAM, clock, 7))
    for k, a in pairs(actor) do put(a, lerpKeys(MOVE[k], clock, 4)) end
    while CUE[qi] and CUE[qi][1] <= clock do local c = CUE[qi]; act(actor[c[2]], c[3], c[4]); qi = qi + 1 end
    if clock > LAST then stop(); say("끝났습니다. 다시 하려면 /연극") end
  end)
end

local function start(m)
  if InCombatLockdown() then say("전투가 끝난 뒤에 해 주세요."); return end
  if not root then build() end
  mode = m; bg:SetShown(m ~= "world"); UIParent:SetAlpha(0); root:Show(); loadModels()
  clock = 0; qi = 1; playing = "wait"; note:SetText("배우 준비 중…")
end

local function check()
  start("green"); playing = "check"; note:SetText("")
  C_Timer.After(2, function()
    if playing ~= "check" then return end
    put(actor.W, -2, 0, 0); put(actor.P, 0, 0, 0); put(actor.H, 2.4, 0, 0); lookAt(0, -11, 1.8, 0, 0, 1.2)
    act(actor.W, "wave"); act(actor.P, "wave"); act(actor.H, "roar")
    for k, a in pairs(actor) do
      local ok, lo, hi = pcall(a.obj.GetMaxBoundingBox, a.obj)
      if ok and lo and hi then say(("%s 키 %.2f"):format(k, hi.z - lo.z)) else say(k .. (a.obj:IsLoaded() and " 불러옴" or " 못 불러옴")) end
    end
  end)
end

-- 새해 인사 출연진: 이름, 모델 번호, 가로 위치, 깊이, 크기, 동작
local CAST = {
  {"멀록1",441,-1.5,-4.5,1,"wave"},{"멀록2",983,-.5,-5,1,"cheer"},{"멀록3",617,.5,-4.6,1,"wave"},{"푸른멀록",486,1.5,-5,1,"cheer"},
  {"코볼트",373,-2.6,-3.6,1,"wave"},{"양",856,2.6,-3.8,1,"stand"},{"닭",304,2.1,-5.2,1,"stand"},
  {"스랄",4527,-3,0,1,"wave"},{"볼바르",5566,-1.8,0,1,"bow"},{"실바나스",11657,-.6,0,1,"bow"},{"티란데",7274,.6,0,1,"wave"},{"마그니",3597,1.8,0,1,"cheer"},{"멕카토크",7006,2.8,-1,1,"cheer"},{"케른",4307,3.6,.6,1,"wave"},
  {"들창코",384,-4.6,3,1.3,"roar"},{"밴클리프",2029,-3,3,1,"wave"},{"누더기",1693,-1.2,4,1.2,"roar"},{"아루갈",2353,.8,3.2,1,"wave"},{"남작 리븐데어",10729,2.6,3.2,1,"bow"},{"패치워크",16174,4.6,4.5,1.2,"roar"},
  {"킹 모쉬",5305,-7,10,1,"roar"},{"오닉시아",8570,-3,20,.6,"roar"},{"네파리안",11380,8,20,.6,"roar"},{"라그나로스",11121,2.5,14,.7,"roar"},{"하카르",15295,7,10,.7,"roar"},
}
local group
local function groupPhoto()
  start("green"); playing = "group"; note:SetText(""); bg:SetColorTexture(1, 0, 1, 1)
  for _, a in pairs(actor) do a.obj:Hide() end
  if not group then
    group = {}
    for i, c in ipairs(CAST) do
      local o = scene:CreateActor(nil, "ModelSceneActorTemplate"); o:SetUseCenterForOrigin(false, false, false)
      group[i] = { obj = o, scale = c[5], name = c[1], anim = c[6], x = c[3], d = c[4] }
    end
  end
  for i, a in ipairs(group) do
    a.obj:SetModelByCreatureDisplayID(CAST[i][2]); if a.obj.SetRequestedScale then a.obj:SetRequestedScale(a.scale) end
    a.obj:SetScale(a.scale); a.obj:Show(); put(a, a.x, a.d, 0)
  end
  lookAt(0, -17, 3.2, 0, 0, 2.6, math.rad(40))
  C_Timer.After(5, function()
    if playing ~= "group" then return end
    local bad = {}
    for _, a in ipairs(group) do if a.obj:IsLoaded() then act(a, a.anim) else bad[#bad + 1] = a.name end end
    say(#bad == 0 and "출연진 25명 모두 준비됨" or ("못 나온 배우: " .. table.concat(bad, ", ")))
  end)
end
local function hideGroup() if group then for _, a in ipairs(group) do a.obj:Hide() end end; if bg then bg:SetColorTexture(0, 1, 0, 1) end end

local function cmd(m)
  m = strtrim(m or "")
  hideGroup()
  if m == "정지" then stop() elseif m == "단체" then groupPhoto() elseif m == "점검" then check() elseif m == "게임" then start("world")
  elseif m == "전사 경비병" then DB.warrior = "guard"; say("전사 역: 스톰윈드 경비병") elseif m == "전사 내캐릭" then DB.warrior = "me"; say("전사 역: 내 캐릭터")
  else start("green") end
end
DB = { warrior = "me" }
SLASH_WOWSKIT1 = "/연극"; SLASH_WOWSKIT2 = "/skit"
SlashCmdList.WOWSKIT = cmd
