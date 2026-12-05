# NetWarden Phase 1: automatic single-laptop checks (PASS / FAIL).
# Run from E:\NetWarden with the venv active, the API running (uvicorn in another terminal),
# $env:PGPASSWORD set, and admin.json present.   Usage:  .\scripts\check_all.ps1
$B    = "http://127.0.0.1:8000/api/v1"
$psql = "E:\Postgre\bin\psql.exe"
if (-not $env:PGPASSWORD) { Write-Host 'Set $env:PGPASSWORD first.' -ForegroundColor Red; exit 1 }

$tmp = Join-Path $env:TEMP "nw_check"
New-Item -ItemType Directory -Force $tmp | Out-Null
$script:results = @()

function Check($name, $ok, $detail = "") {
    if ($ok) { $s = "PASS"; $c = "Green" } else { $s = "FAIL"; $c = "Red" }
    Write-Host ("[{0}] {1}   {2}" -f $s, $name, $detail) -ForegroundColor $c
    $script:results += [pscustomobject]@{ Name = $name; Ok = [bool]$ok }
}
function Code { (& curl.exe -s -o NUL -w "%{http_code}" @args) }
function J($file, $json) { $p = Join-Path $tmp $file; Set-Content $p $json -Encoding ascii; return "@$p" }
function B64($s) {
    $s = $s.Replace('-', '+').Replace('_', '/')
    switch ($s.Length % 4) { 2 { $s += '==' } 3 { $s += '=' } }
    [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($s))
}
$H = 'Content-Type: application/json'

Write-Host "`n--- Backend and database ---" -ForegroundColor Cyan
$health = (& curl.exe -s "$B/health") -join ""
Check "GET /health returns 200"          ((Code "$B/health") -eq "200")
Check "health: database true"            ($health -match '"database":\s*true') $health
$whoami = (& curl.exe -s "$B/whoami") -join ""
Check "whoami from this PC is LOCAL"     ($whoami -match '"verdict":\s*"LOCAL"' -or $whoami -match '(?i)"local"') $whoami
$ns = (netstat -an | findstr 5432) -join "`n"
Check "5432 listens on 127.0.0.1 only"   (($ns -match '127\.0\.0\.1:5432\s+0\.0\.0\.0:0\s+LISTENING') -and ($ns -notmatch '0\.0\.0\.0:5432\s+0\.0\.0\.0:0\s+LISTENING') -and ($ns -notmatch '\[::\]:5432'))
Check "API-to-DB link ESTABLISHED (127.0.0.1 both ends)" ($ns -match '127\.0\.0\.1:\d+\s+127\.0\.0\.1:5432\s+ESTABLISHED')

Write-Host "`n--- Status codes ---" -ForegroundColor Cyan
$email = "check$(Get-Random -Maximum 99999)@example.com"
$good  = J "good.json"  ('{"email":"' + $email + '","password":"Passw0rdTest"}')
$wrong = J "wrong.json" ('{"email":"' + $email + '","password":"wrongpass1"}')
$bad   = J "bad.json"   '{"email":"nope","password":"Passw0rdTest"}'
$dev   = J "dev.json"   '{"name":"Phone","ip_address":"192.168.1.50","mac_address":"AA:BB:CC:DD:EE:01","device_type":"phone"}'
$jar   = Join-Path $tmp "user.txt"; $jarA = Join-Path $tmp "admin.txt"
Remove-Item $jar, $jarA -ErrorAction SilentlyContinue

Check "register bad input -> 400"        ((Code -X POST "$B/auth/register" -H $H -d $bad) -eq "400")
Check "register -> 201"                  ((Code -X POST "$B/auth/register" -H $H -d $good) -eq "201")
Check "login wrong password -> 401"      ((Code -X POST "$B/auth/login" -H $H -d $wrong) -eq "401")
Check "/auth/me without cookie -> 401"   ((Code "$B/auth/me") -eq "401")
Check "login -> 200"                     ((Code -c $jar -X POST "$B/auth/login" -H $H -d $good) -eq "200")
Check "/auth/me with cookie -> 200"      ((Code -b $jar "$B/auth/me") -eq "200")
Check "create device -> 201"             ((Code -b $jar -X POST "$B/devices" -H $H -d $dev) -eq "201")
Check "list devices -> 200"              ((Code -b $jar "$B/devices") -eq "200")
Check "missing device -> 404"            ((Code -b $jar "$B/devices/999999") -eq "404")
Check "admin route, normal user -> 403"  ((Code -b $jar "$B/admin/stats") -eq "403")
Check "admin route, logged out -> 401"   ((Code "$B/admin/stats") -eq "401")
if (Test-Path admin.json) {
    Check "admin login -> 200"           ((Code -c $jarA -X POST "$B/auth/login" -H $H -d "@admin.json") -eq "200")
    Check "admin route, admin -> 200"    ((Code -b $jarA "$B/admin/stats") -eq "200")
} else { Write-Host "[SKIP] admin checks (admin.json missing)" -ForegroundColor Yellow }

Write-Host "`n--- JWT and cookie ---" -ForegroundColor Cyan
$hdrs = (& curl.exe -s -i -X POST "$B/auth/login" -H $H -d $good) -join "`n"
$sc = ($hdrs -split "`n" | Where-Object { $_ -match '(?i)^set-cookie' }) -join " "
Check "cookie has HttpOnly"              ($sc -match '(?i)httponly')
Check "cookie has SameSite=strict"       ($sc -match '(?i)samesite=strict')
$line = Get-Content $jar | Where-Object { $_ -match "token" } | Select-Object -First 1
if ($line) {
    $tok = ($line -split "`t")[-1].Trim().Split('.')
    $hd = B64 $tok[0] | ConvertFrom-Json
    $cl = B64 $tok[1] | ConvertFrom-Json
    Check "JWT alg is HS256"             ($hd.alg -eq "HS256") $hd.alg
    if ($cl.exp -and $cl.iat) { Check "JWT lifetime 15-30 min" ((($cl.exp - $cl.iat) -ge 900) -and (($cl.exp - $cl.iat) -le 1800)) "$($cl.exp - $cl.iat) s" }
    else { Write-Host "[INFO] claims: $($cl | ConvertTo-Json -Compress)" -ForegroundColor Yellow }
} else { Check "JWT cookie saved" $false }

Write-Host "`n--- Encryption ---" -ForegroundColor Cyan
$ph = (& $psql -U netwarden_user -h 127.0.0.1 -d netwarden_db -t -A -c "select password_hash from users limit 1;") -join ""
$me = (& $psql -U netwarden_user -h 127.0.0.1 -d netwarden_db -t -A -c "select mac_encrypted from devices limit 1;") -join ""
Check "password_hash is bcrypt (\$2b\$)" ($ph -like '$2b$*') ($ph.Substring(0, [Math]::Min(12, $ph.Length)))
Check "mac_encrypted is Fernet (gAAAA)"  ($me -like 'gAAAA*') ($me.Substring(0, [Math]::Min(10, $me.Length)))
$api = (& curl.exe -s -b $jar "$B/devices") -join ""
Check "API returns decrypted MAC"        ($api -match 'AA:BB:CC:DD:EE:01')

Write-Host "`n--- Socket tests 1 and 3 (same PC) ---" -ForegroundColor Cyan
$busy = netstat -an | findstr ":9000" | findstr LISTENING
if ($busy) { Write-Host "[WARN] Something already listens on 9000. Stop old servers first." -ForegroundColor Yellow }
$lan = if ($health -match '"ip":\s*"([0-9.]+)"') { $Matches[1] } else { "" }
function SockTest($label, $bind, $target, $expect) {
    $log = Join-Path $tmp "srv.log"; Remove-Item $log -ErrorAction SilentlyContinue
    $p = Start-Process python -ArgumentList @("-u", "sockets/server.py", "--host", $bind) -PassThru -WindowStyle Hidden -RedirectStandardOutput $log
    Start-Sleep -Seconds 2
    $out = (& python sockets/client.py $target 2>&1) -join " "
    Start-Sleep -Seconds 1
    Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
    $srv = if (Test-Path $log) { Get-Content $log -Raw } else { "" }
    Check "$label client got LOCAL"       ($out -match "LOCAL") $out
    Check "$label server saw $expect"     ($srv -match [regex]::Escape("client=$expect")) ($srv.Trim())
}
SockTest "Test 1" "127.0.0.1" "127.0.0.1" "127.0.0.1"
if ($lan) { SockTest "Test 3" "0.0.0.0" $lan $lan } else { Write-Host "[SKIP] Test 3 (no IP in /health)" -ForegroundColor Yellow }

Write-Host "`n--- Summary ---" -ForegroundColor Cyan
$fail = ($script:results | Where-Object { -not $_.Ok }).Count
Write-Host ("{0} passed, {1} failed" -f ($script:results.Count - $fail), $fail) -ForegroundColor $(if ($fail) { "Red" } else { "Green" })
Write-Host "`nStill manual: PostgreSQL stop -> health false, Test 2, Test 4, remote whoami, port 5432 from partner." -ForegroundColor Yellow
Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
