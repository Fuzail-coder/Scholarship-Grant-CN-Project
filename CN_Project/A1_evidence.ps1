# Phase 1 evidence for 3.1 (status codes). Run from CN_Project with the API running on :8000.
# Open /docs first and CHECK the exact JSON field names for register/login, then edit below.
$base  = "http://127.0.0.1:8000/api/v1"
$out   = "..\evidence"; New-Item -ItemType Directory -Force $out | Out-Null
$studentEmail = "CHANGE_ME@itu.edu.pk"; $studentPass = "Test@1234"
$adminEmail   = "CHANGE_ME_ADMIN@itu.edu.pk"; $adminPass = "Admin@1234"

function Run($name, $args_) {
  Write-Host "`n=== $name ===" -ForegroundColor Cyan
  & curl.exe -v @args_ 2>&1 | Tee-Object -FilePath "$out\$name.txt"
}
function Body($json) { $f = "$out\_b.json"; Set-Content -Path $f -Value $json -Encoding ascii; return "@$f" }

Run "200_health"        @("$base/health")
Run "200_whoami"        @("$base/whoami")
Run "200_portal_info"   @("$base/portal-info")
Run "400_bad_login_body" @("-X","POST","$base/auth/login","-H","Content-Type: application/json","-d",(Body '{"email":"not-an-email"}'))
Run "401_wrong_password" @("-X","POST","$base/auth/login","-H","Content-Type: application/json","-d",(Body "{`"email`":`"$studentEmail`",`"password`":`"wrong`"}"))
Run "401_me_no_cookie"  @("$base/auth/me")
Run "200_login_student" @("-c","$out\student.cookie","-X","POST","$base/auth/login","-H","Content-Type: application/json","-d",(Body "{`"email`":`"$studentEmail`",`"password`":`"$studentPass`"}"))
Run "200_me_student"    @("-b","$out\student.cookie","$base/auth/me")
Run "403_student_on_admin" @("-b","$out\student.cookie","$base/admin/summary")
Run "200_login_admin"   @("-c","$out\admin.cookie","-X","POST","$base/auth/login","-H","Content-Type: application/json","-d",(Body "{`"email`":`"$adminEmail`",`"password`":`"$adminPass`"}"))
Run "200_admin_summary" @("-b","$out\admin.cookie","$base/admin/summary")
Run "404_application"   @("-b","$out\admin.cookie","$base/applications/APP-999")
Run "404_unknown_route" @("$base/does-not-exist")
Write-Host "`nDone. Files are in $out . 201 (register/scholarship) and 500 need separate steps, see the instructions." -ForegroundColor Green
