#!/usr/bin/env bash
# Smoke-test a running Zinnia demo (local server, container or staging).
#   tools/smoke.sh [base_url]          default http://127.0.0.1:8000
# Expects the helloworld fixture to be loaded (see docker/entrypoint.sh).
set -uo pipefail
BASE=${1:-http://127.0.0.1:8000}
fail=0
check() {  # url expected_status [expected_text]
  local body status
  body=$(curl -s -o /dev/stdout -w '\n%{http_code}' -H 'Host: localhost' "$BASE$1")
  status=${body##*$'\n'}; body=${body%$'\n'*}
  if [[ $status != "$2" ]]; then
    printf 'FAIL %-40s status %s (expected %s)\n' "$1" "$status" "$2"; fail=1
  elif [[ -n ${3:-} && $body != *"$3"* ]]; then
    printf 'FAIL %-40s missing "%s"\n' "$1" "$3"; fail=1
  else
    printf 'OK   %-40s %s %s\n' "$1" "$status" "${3:+contains \"$3\"}"
  fi
}
check /                                  301
check /blog/                             200 'Hello World !'
check /blog/2012/01/01/hello-world/      200 'Hello World !'
check /blog/categories/                  200 'Uncategorized'
check /blog/tags/                        200 'welcome'
check /blog/authors/admin/               200 'Hello World !'
check '/blog/search/?pattern=hello'      200 'Hello World !'
check /blog/feeds/                       200 'Hello World !'
check /sitemap.xml                       200 'sitemap-blog.xml'
check /sitemap-blog.xml                  200 'hello-world'
check /admin/login/                      200 'Django administration'
check /static/zinnia/theme/css/screen.css 200
check /blog/2099/01/01/does-not-exist/   404
# XML-RPC: the MetaWeblog/pingback endpoint answers a method list
rpc=$(curl -s -H 'Host: localhost' -H 'Content-Type: text/xml' --data \
  '<?xml version="1.0"?><methodCall><methodName>system.listMethods</methodName></methodCall>' \
  "$BASE/xmlrpc/")
if [[ $rpc == *pingback.ping* && $rpc == *metaWeblog.newPost* ]]; then
  echo 'OK   /xmlrpc/ system.listMethods            pingback.ping, metaWeblog.newPost'
else echo 'FAIL /xmlrpc/ system.listMethods'; fail=1; fi
[[ $fail == 0 ]] && echo "SMOKE TEST PASSED" || echo "SMOKE TEST FAILED"
exit $fail
