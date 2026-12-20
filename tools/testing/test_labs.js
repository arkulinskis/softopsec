global.window = {};
require(require('path').join(__dirname, '..', '..', 'theme', 'assets', 'px-labs.js'));
const T = window.PX.labTest, a = require('assert');
// hash
a(!T.hashOk(T.hashModel('md5', 8, 'alnum', false)), 'start fails');
a(T.hashOk(T.hashModel('bcrypt12', 12, 'all', true)), 'bcrypt12 passes');
a(!T.hashOk(T.hashModel('sha256s', 16, 'all', true)), 'salted fast fails');
// scan
a(T.scanRun('nmap -sn 10.10.20.0/24').out.includes('6 hosts up'));
a(!T.scanRun('nmap 10.10.20.23').out.includes('16379'), 'default scan misses');
a(T.scanRun('nmap -p- 10.10.20.23').out.includes('16379'));
a(T.scanRun('nmap -sV -p 16379 10.10.20.23').found);
a(T.scanRun('nmap 8.8.8.8').scopeHit);
a(T.scanRun('nmap -sV 10.10.20.10').out.includes('OpenSSH'));
// sqli
let r = T.sqlLogin("' OR '1'='1' -- ", 'x', false); a(r.bypass && r.user.role === 'admin', JSON.stringify(r));
r = T.sqlLogin("admin' -- ", '', false); a(r.bypass && r.user.username === 'admin');
r = T.sqlLogin("admin'", '', false); a(r.error, 'error');
r = T.sqlLogin("' OR 1=1 -- ", 'x', true); a(!r.user, 'param blocks');
r = T.sqlLogin('admin', 'Wq7#pL2v!xR9', false); a(r.user && !r.bypass);
r = T.sqlLogin("x' UNION SELECT 1 -- ", '', false); a(r.union);
// xss
a(T.xssAnalyze('<script>alert(1)</script>', 'body', false, false).fires);
a(T.xssAnalyze('<img src=x onerror=alert(1)>', 'body', false, false).hit.auto);
a(!T.xssAnalyze('<img src=x onerror=alert(1)>', 'body', true, false).fires);
a(T.xssAnalyze('<img src=x onerror=alert(1)>', 'body', false, true).blocked);
a(T.xssAnalyze('" onmouseover="alert(1)', 'attr', false, false).fires);
a(T.xssAnalyze('"><script>alert(1)</script>', 'attr', false, false).fires);
a(!T.xssAnalyze('hello <b>there</b>', 'body', false, false).fires);
// idor
a(T.idorFetch('10413', false).other);
a(T.idorFetch('10413', true).status === 404);
a(T.idorFetch('10412', true).status === 200);
a(T.idorFetch('abc', false).status === 400);
// jwt
a(T.sha256hex('abc') === 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad', 'sha');
const ok = T.jwtMake(T.JWT.header, T.JWT.payload, 'hs', T.JWT.weak);
a(T.jwtVerify(ok, 'legacy').status === 403);
const adm = T.JWT.payload.replace('customer', 'admin');
const none = T.jwtMake('{"alg":"none","typ":"JWT"}', adm, 'none');
a(T.jwtVerify(none, 'legacy').status === 200); a(T.jwtVerify(none, 'hardened').status === 401);
const weak = T.jwtMake(T.JWT.header, adm, 'hs', 'changeme');
a(T.jwtVerify(weak, 'legacy').status === 200); a(T.jwtVerify(weak, 'hardened').status === 401);
const tamper = T.jwtMake(T.JWT.header, adm, 'raw:' + ok.split('.')[2]);
a(T.jwtVerify(tamper, 'legacy').status === 401);
console.log('LAB ENGINE TESTS PASSED');
