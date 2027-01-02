// 消防の出動情報の読み取りテスト（実際のページの書式をまねた見本）
import { parseSource, SOURCES, fireKind, townPart, robotsAllows, inOtherPref, sapporoPageAge, ownCityCut } from './src/official.js';
const now = new Date('2026-11-03T00:00:00Z'); // 日本時間 11/3 9:00
const src = id => SOURCES.find(s => s.id === id);
const results = []; const ok = (n, c, d = '') => results.push({ name: n, ok: !!c, detail: String(d) });
const sapporo = `<h2>現在の災害出動</h2>〇札幌市<BR>\r\n　　●火災出動<BR>\r\n　　　・中央区南6条西23丁目（08時40分）<BR>\r\n<BR>\r\n〇江別市<BR>\r\n　　現在出動中の災害はありません<BR>\r\n<h2>現在の救急出動</h2>〇札幌市<BR>
<h2>過去の災害出動</h2>\r\n<TABLE>\r\n<TR>\r\n<TD WIDTH=350 ALIGN=CENTER>\r\n<FONTSIZE=+1>本日（03日）\r\n</TD>\r\n<TD WIDTH=350 ALIGN=CENTER>\r\n<FONTSIZE=+1>昨日（02日）\r\n</TD>\r\n</TR>
<TR>\r\n<TD ALIGN=LEFT COLSPAN=2>\r\n<FONTSIZE=+1>〇札幌市\r\n</TD>\r\n</TR>\r\n<TR>\r\n<TD ALIGN=LEFT VALIGN=TOP>\r\n●救助出動<BR>\r\n・東区北43条東3丁目（03時51分）<BR>\r\n</TD><TD ALIGN=LEFT VALIGN=TOP>●火災出動<BR>\r\n・北区北32条西7丁目（22時46分）<BR>\r\n・西区山の手4条10丁目（09時47分）<BR>\r\n●車両火災出動<BR>\r\n・南区澄川6条4丁目（06時54分）<BR>\r\n●警戒出動<BR>\r\n・豊平区豊平8条11丁目（22時59分）<BR>\r\n</TD></TR>
<TR>\r\n<TD ALIGN=LEFT COLSPAN=2>\r\n<FONTSIZE=+1>〇千歳市\r\n</TD>\r\n</TR>\r\n<TR>\r\n<TD ALIGN=LEFT VALIGN=TOP>●建物火災出動<BR>\r\n・北栄2丁目（01時10分）<BR>\r\n</TD><TD>\r\n</TD></TR></TABLE>`;
const s = parseSource(sapporo, src('sapporo'), now);
const f = k => s.find(x => x.town === k);
ok('札幌: 現在の火災出動', f('南6条西23丁目') && f('南6条西23丁目').city === '札幌市中央区' && f('南6条西23丁目').at === '2026-11-02T23:40:00.000Z', JSON.stringify(f('南6条西23丁目')));
ok('札幌: 昨日の火災・車両火災', f('北32条西7丁目') && f('北32条西7丁目').at === '2026-11-02T13:46:00.000Z' && f('澄川6条4丁目') && f('澄川6条4丁目').kind === '車両火災', JSON.stringify(s.map(x => x.town)));
ok('札幌: 救助・警戒は捨てる', !f('北43条東3丁目') && !f('豊平8条11丁目'));
ok('札幌: 千歳市（区のない市）', f('北栄2丁目') && f('北栄2丁目').city === '千歳市' && f('北栄2丁目').kind === '建物火災');
ok('札幌: 48時間より古い「西区山の手」は昨日9:47なので残る', f('山の手4条10丁目'));
// 夜0時をすぎても前の日のままのページ（2027-01-02）。見本は「本日（03日）」なので、11/4 0:05 に読む
{ const at = (html, t) => parseSource(html, src('sapporo'), new Date(t));
  const key = l => l.map(x => `${x.city}|${x.town}|${x.at}`).sort();
  const late = at(sapporo, '2026-11-03T15:05:00Z'), before = new Set(key(s));
  ok('札幌: 0時すぎに前の日のページを読んでも、日付がずれない', late.length >= 3 && key(late).every(k => before.has(k)), JSON.stringify(key(late)));
  const fresh = sapporo.replace('本日（03日）', '本日（04日）').replace('昨日（02日）', '昨日（03日）');
  ok('札幌: 新しい日のページは、その日の日付で読む', at(fresh, '2026-11-03T15:05:00Z').some(x => x.town === '北32条西7丁目' && x.at === '2026-11-03T13:46:00.000Z'));
  const cur = at(sapporo.replace('08時40分', '23時50分'), '2026-11-03T15:05:00Z').find(x => x.town === '南6条西23丁目');
  ok('札幌: 「現在」の 23:50 を0時すぎに読んだら昨日', cur && cur.at === '2026-11-03T14:50:00.000Z', JSON.stringify(cur));
  const nohead = sapporo.replace('本日（03日）', '').replace('昨日（02日）', '');
  ok('札幌: 見出しが読めないときは、0〜1時台だけ過去の表を読まない', !at(nohead, '2026-11-03T15:05:00Z').some(x => x.town === '北32条西7丁目') && at(nohead, '2026-11-03T00:00:00Z').some(x => x.town === '北32条西7丁目'));
  ok('札幌: 月・年をまたぐ見出しの日', sapporoPageAge('本日（３１日）', new Date('2026-12-31T15:10:00Z')) === 1 && sapporoPageAge('本日（01日）', new Date('2026-12-31T15:10:00Z')) === 0 && sapporoPageAge('本日（20日）', new Date('2026-12-31T15:10:00Z')) === null);
}
// 札幌圏の札幌市以外は、町名の前に市の名前が付くことがある（2026-11〜12 に千歳・北広島・恵庭・江別で34件が「千歳市千歳市富士」になっていた）
const sc = parseSource(sapporo.replace('・北栄2丁目（', '・千歳市富士2丁目（01時05分）<BR>\r\n・北栄2丁目（'), src('sapporo'), now).filter(x => x.city === '千歳市');
ok('札幌: 町名から自分の市の名前を外し、もとの書き方は idTown に残す', sc.length === 2 && sc[0].town === '富士2丁目' && sc[0].idTown === '千歳市富士2丁目' && sc[1].town === '北栄2丁目' && !('idTown' in sc[1]), JSON.stringify(sc));
ok('市の名前を外すのは先頭だけ・本当の町名は切らない', ownCityCut('千歳市', '千歳市富士') === '富士' && ownCityCut('千歳市', '富士') === '' && ownCityCut('千歳市', '千歳市') === '' && ownCityCut('養父市', '養父市場') === '' && ownCityCut('市川市', '市川南') === '' && ownCityCut('千歳市', null) === '');
const kyoto = '<p>2026年11月3日 (8時56分現在)</p><p>【火災】</p><p>11月3日8時16分頃、右京区太秦中筋町付近の火災に、消防隊等が出動しています。</p><p>11月3日7時00分頃、左京区北白川の災害に、消防隊等が出動しています。</p>';
const k = parseSource(kyoto, src('kyoto'), now);
ok('京都: 区だけの表記を京都市○○区に', k.length === 1 && k[0].city === '京都市右京区' && k[0].town === '太秦中筋町' && k[0].status === '出動', JSON.stringify(k));
const okayama = '<li>11月03日　02:31入電　岡山市北区辰巳地内、目標御南中学校口交差点　東　４３０メートル付近で、建物火災のため消防車が出動しています。</li><li>11月03日　02:29入電　岡山市南区妹尾地内、目標南ノ町踏切　北　１１９メートル付近で、救急支援のため消防車が出動しています。</li>';
const o = parseSource(okayama, src('okayama'), now);
ok('岡山: 目標物・距離は捨て、町名まで', o.length === 1 && o[0].city === '岡山市北区' && o[0].town === '辰巳' && o[0].kind === '建物火災', JSON.stringify(o));
const chikugo = '<p>11/02 14:20出動のうきは市浮羽町三春付近の枯草火災は、鎮火しました。</p><p>11/02 15:00出動の久留米市城南町付近の救急支援出動は終了しました。</p>';
const c = parseSource(chikugo, src('chikugo-kurume'), now);
ok('筑後: 広域でも市町名で振り分け・鎮火', c.length === 1 && c[0].city === 'うきは市' && c[0].town === '浮羽町三春' && c[0].kind === '枯草火災' && c[0].status === '鎮火', JSON.stringify(c));
const sendai = '<li>青葉区愛子東五丁目で救急活動支援のため消防車が出場しています</li><li>太白区八木山香澄町付近で建物火災のため消防車が出場しています</li>';
const sd = parseSource(sendai, src('sendai'), now), sd2 = parseSource(sendai, src('sendai'), new Date(+now + 600e3));
ok('仙台: 時刻のない「出場中」ページは見つけた時刻で、同じ発表は同じキー', sd.length === 1 && sd[0].city === '仙台市太白区' && sd[0].town === '八木山香澄町' && sd[0].kind === '建物火災' && sd[0].key && sd[0].key === sd2[0].key, JSON.stringify(sd));
ok('種別: 自動火災報知設備は火災にしない', fireKind('自動火災報知設備鳴動のため出動') === null && fireKind('●車両火災出動') === '車両火災');
ok('町名: 番地は捨てる', townPart('赤羽西2丁目3番地付近') === '赤羽西2丁目' && townPart('浮羽町三春付近の枯草火災') === '浮羽町三春');
ok('robots.txt: 禁止なら読まない', robotsAllows('User-agent: *\nDisallow: /', 'http://x.jp/a.html') === false && robotsAllows('User-agent: *\nDisallow: /admin/', 'http://x.jp/saigai/a.html') === true && robotsAllows('', 'http://x.jp/') === true);

// ktaiwork（名古屋市など、消防メールのブログ版）: 誤報は捨て、発生と鎮火は同じ火事に
const ktai = { id: 't-nagoya', name: '名古屋市消防局', pref: '愛知県', type: 'sentence', wardCity: '名古屋市' };
const kh = '<h2>火災誤報</h2><p>2026年11月02日16時28分頃、中川区本前田町　地内から火災との通報で消防車が出動しましたが、火災ではありませんでした。</p><h2>火災発生</h2><p>2026年11月02日16時30分頃、中川区本前田町　地内から火災の通報があり消防車が出動しています。</p><h2>火災鎮火</h2><p>2026年11月02日12時38分頃に発生した　天白区八事天道　地内の火災は　2026年11月02日13時14分　に鎮火しました。</p>';
const kt = parseSource(kh, ktai, now);
ok('ktaiwork: 誤報は取り消しの印に、区を名古屋市○○区に', kt.length === 3 && kt.some(x => x.status === '誤報' && x.town === '本前田町' && x.at === '2026-11-02T07:28:00.000Z') && kt.some(x => x.city === '名古屋市中川区' && x.town === '本前田町' && x.status === '出動') && kt.some(x => x.city === '名古屋市天白区' && x.town === '八事天道' && x.status === '鎮火'), JSON.stringify(kt));
// 1つの市だけのページ（市名が書かれない）
const single = { id: 't-nagaoka', name: '長岡市消防本部', pref: '新潟県', type: 'sentence', city: '長岡市' };
const sg = parseSource('<p>11月02日 16:17 今朝白一丁目付近で建物火災が発生し、消防車が出動しています。</p><p>11月02日 15:00 現在、出動中の災害はありません</p>', single, now);
ok('単独市ページ: 市名がなくても町名を読む', sg.length === 1 && sg[0].city === '長岡市' && sg[0].town === '今朝白一丁目' && sg[0].kind === '建物火災', JSON.stringify(sg));

const nemuro = { id: 't-nemuro', name: '根室市消防本部', pref: '北海道', type: 'sentence', city: '根室市' };
const nm = parseSource('<p>11月02日午後03時48分昭和町4丁目建物火災のため消防車が出動しました。</p><p>11月02日午前00時30分珸瑤瑁1丁目林野火災のため消防車が出動しました。</p><p>住宅用火災警報器を設置しましょう</p>', nemuro, now);
ok('午前・午後の時刻、町名の直後に「建物火災」', nm.length === 2 && nm.some(x => x.town === '昭和町4丁目' && x.kind === '建物火災' && x.at === '2026-11-02T06:48:00.000Z') && nm.some(x => x.town === '珸瑤瑁1丁目' && x.kind === '林野火災' && x.at === '2026-11-01T15:30:00.000Z'), JSON.stringify(nm));
const ichikawa = { id: 't-ichikawa', name: '市川市消防局', pref: '千葉県', type: 'sentence', city: '市川市' };
const ic = parseSource('<p>11月2日午後8時6分頃市川市南大野2丁目4番付近で発生した、中高層建物火災は、鎮火いたしました。</p>', ichikawa, now);
ok('市名つき・番地は捨てる・中高層建物火災', ic.length === 1 && ic[0].town === '南大野2丁目' && ic[0].kind === '建物火災' && ic[0].status === '鎮火', JSON.stringify(ic));
ok('お知らせ・警報器・件数は火災にしない', fireKind('住宅用火災警報器を設置しましょう') === null && fireKind('火災件数（速報値）11月01日現在') === null && fireKind('現在、火災等の災害は発生していません。') === null);

// WordPress（本文に日付がない）: 投稿日＋本文の覚知時刻
const wp1 = { id: 't-joetsu', name: '上越市', pref: '新潟県', type: 'wp', city: '上越市' };
const wh = `<article id="post-1"><h2>火災誤報連絡</h2><time datetime="2026-11-02T06:10:00+09:00">2026年11月2日 06:10</time><p>上越南消防署</p><p>覚知 05時58分</p><p>上越市寺町3丁目6-37付近の福祉建物火災は、火災ではありませんでした。</p></article>
<article id="post-2"><h2>火災発生連絡</h2><time datetime="2026-11-02T05:58:00+09:00">2026年11月2日 05:58</time><p>上越南消防署</p><p>覚知 05時58分</p><p>上越市寺町3丁目6-37付近で福祉建物火災が発生しました。</p></article>
<article id="post-3"><h2>災害情報</h2><time datetime="2026-11-02T15:12:00+09:00">2026年11月2日 15:12</time><p>ただいま、会津美里町吉田字村中乙地内の、その他火災のため消防車が出動しています。</p></article>`;
const wj = parseSource(wh.split('<article id="post-3">')[0], wp1, now), wa = parseSource(wh, { id: 't-aizu', name: '会津', pref: '福島県', type: 'wp' }, now);
ok('WordPress: 投稿日＋覚知時刻、誤報は取り消しの印', wj.length === 2 && wj.some(x => x.town === '寺町3丁目' && x.kind === '建物火災' && x.at === '2026-11-01T20:58:00.000Z' && x.status !== '誤報') && wj.some(x => x.status === '誤報' && x.at === '2026-11-01T20:58:00.000Z'), JSON.stringify(wj));
ok('WordPress: 「ただいま、○○町…地内の」', wa.some(x => x.city === '会津美里町' && x.town === '吉田字村中乙' && x.kind === 'その他火災' && x.at === '2026-11-02T06:12:00.000Z'), JSON.stringify(wa));

const mz = parseSource('<p>火災情報（日向市消防本部） 11月02日13時45分頃、日向市大字富高付近で建物火災が発生しました。</p><p>彦根市消防本部から 11月02日 10:20 彦根市消防本部管内で火災が発生しました。</p>', { id: 't-mz', name: 'x', pref: '宮崎県', type: 'sentence' }, now);
ok('見出しの「（○○市消防本部）」は町名にしない', mz.length === 1 && mz[0].city === '日向市' && mz[0].town === '大字富高', JSON.stringify(mz));
const cg = parseSource('<p>11月02日13時21分頃、茅ヶ崎市 元町 付近で建物火災が発生し、消防車が出動しております。</p><p>11月02日12時50分頃、茅ヶ崎市 柳島海岸 付近で救急事案が発生し、消防車が出動しております。</p>', { id: 't-cg', name: 'x', pref: '神奈川県', type: 'sentence' }, now);
ok('「茅ヶ崎市 元町 付近で」（市と町の間に空白）・救急は捨てる', cg.length === 1 && cg[0].city === '茅ヶ崎市' && cg[0].town === '元町', JSON.stringify(cg));
const mu = parseSource('<p>11月2日13時40分ころ、南魚沼市蛭窪に建物火災のため出動しました。</p>', { id: 't-mu', name: 'x', pref: '新潟県', type: 'sentence' }, now);
ok('「南魚沼市蛭窪に建物火災のため」の「に」は町名に含めない', mu.length === 1 && mu[0].town === '蛭窪', JSON.stringify(mu));
const hk = parseSource('<p>彦根市消防本部から 11月02日 10:20 彦根市消防本部管内で火災が発生しました。</p>', { id: 't-hk', name: 'x', pref: '滋賀県', type: 'sentence' }, now);
ok('町名が読めなければ市区町村までにする', hk.length === 1 && hk[0].city === '彦根市' && hk[0].town === '', JSON.stringify(hk));
// 茨城県の出動情報（いま出動中だけを載せるページ）: 一覧へのリンク「過去の火災・事故発生情報」を火事にしない
const ib = { id: 't-oarai', name: '大洗町の消防（出動情報）', pref: '茨城県', city: '大洗町', type: 'sentence', current: true };
const ib0 = parseSource('<h1>現在の火災・事故発生情報</h1><p>現在、大洗町内で災害は発生しておりません。</p><p><a href="annai_list.html">過去の火災・事故発生情報</a></p><p>過去の火災・事故発生情報はこちら</p>', ib, now);
ok('「過去の火災・事故発生情報」（リンク）は火事にしない', ib0.length === 0 && fireKind('過去の火災・事故発生情報') === null, JSON.stringify(ib0));
const ib1 = parseSource('<p>磯浜町付近で建物火災が発生し、消防車が出動しています。</p><p><a href="annai_list.html">過去の火災・事故発生情報</a></p>', ib, now);
ok('いま出動中のページ（時刻なし）の火事は、これまでどおり読む', ib1.length === 1 && ib1[0].city === '大洗町' && ib1[0].town === '磯浜町' && ib1[0].kind === '建物火災', JSON.stringify(ib1));
// 隣の都府県へ応援に出た発表は、この市の火事にしない（2026-12-29：市川市4件・奈良市と生駒市4件を自分の市の火事にしていた）
const op = parseSource('<p>11月2日午後6時43分頃東京都江戸川区西瑞江3丁目付近で発生した火災のため、消防車が出動しています。</p><p>11月2日午後8時6分頃市川市中山1丁目付近で発生した建物火災は、鎮火いたしました。</p>', ichikawa, now);
ok('ほかの都道府県の発表は捨て、自分の市の火事は残す', op.length === 1 && op[0].town === '中山1丁目', JSON.stringify(op));
ok('ほかの都道府県か：先頭だけを見る', inOtherPref('奈良県', 'の京都府京都その他町名') && inOtherPref('千葉県', '東京都江戸川区東小岩') && !inOtherPref('宮崎県', '阿波岐原町宮崎県運転免許センター北西')
  && !inOtherPref('千葉県', '千葉県市川市中山') && !inOtherPref('宮崎県', '都北町') && !inOtherPref('千葉県', ''));
// 茨城県: 枠のページ annai.html ではなく、終わった火事も日時つきで残る past_list.html を読む（2026-12-29・実際のページの書式）
const isk = src('a-www-ibaraki-sirei-jp-saigai-ishioka-annai-html');
ok('茨城: 石岡市は past_list.html を読み、時刻のある行だけを使う', isk && isk.url === 'https://www.ibaraki-sirei.jp/saigai/ishioka/past_list.html' && isk.current === false, isk && isk.url);
ok('茨城: 19ページとも past_list.html', SOURCES.filter(s => /ibaraki-sirei/.test(s.url)).length === 19 && SOURCES.filter(s => /ibaraki-sirei/.test(s.url)).every(s => /past_list\.html$/.test(s.url)));
const ibPast = '<html><head><meta http-equiv="Content-type" content="text/html; charset=Shift_JIS"></head><body><table border="0" cellpadding="3">'
  + '<div align="left"><strong>その他情報 2026年11月02日14時37分ころ発生した石岡市大砂付近の調査事案は、活動を終了しました。<br><br><br></strong></div>'
  + '<div align="left"><strong>火災情報 2026年11月02日13時07分ころ発生した石岡市染谷付近の車両火災は、活動を終了しました。<br><br><br></strong></div>'
  + '<div align="left"><strong>救助情報 2026年11月02日09時40分ころ発生した石岡市柿岡付近の交通事故事案は、活動を終了しました。<br><br><br></strong></div>'
  + '<div align="left"><strong>火災情報 2026年11月01日16時22分ころ発生した石岡市府中４丁目付近の建物火災は、活動を終了しました。<br><br><br></strong></div>'
  + '<div align="left"><strong>高速火災情報 2026年11月01日19時16分ころ発生した常磐道 下り 中郷ＳＡ付近の高速火災は、活動を終了しました。<br><br><br></strong></div>';
const ip = parseSource(ibPast, isk, now);
ok('茨城: 火災だけ・町名と時刻（調査・事故・高速道路は捨てる）', ip.length === 2 && ip[0].city === '石岡市' && ip[0].town === '染谷' && ip[0].kind === '車両火災' && ip[0].at === '2026-11-02T04:07:00.000Z'
  && ip[1].town === '府中4丁目' && ip[1].kind === '建物火災', JSON.stringify(ip));
// 枚方寝屋川（日時を「00月00日 00時00分」と伏せて載せる・2026-12-30 の実際のページの書式）
const hk2 = '<div><span>現在発生している災害</span></div><ul><li><span>00月00日 00時00分頃 寝屋川市河北東町 付近で調査が発生。</span></li>'
  + '<li><span>00月00日 00時00分頃 枚方市宮之阪２丁目 付近で一般建物火災が発生。</span></li><li><span>00月00日 00時00分頃 枚方市大垣内町２丁目 付近でその他火災が発生。</span></li></ul>'
  + '<div><span>災害経過情報</span></div><ul><li><span>00月00日 00時00分頃発生した 枚方市池之宮２丁目 付近の一般建物火災は鎮火しました。</span></li></ul>';
const hr = parseSource(hk2, src('hirakata'), now);
ok('枚方寝屋川: いま出動中の欄の火災だけ・伏せた日時は使わず見つけた時刻', hr.length === 2 && hr[0].city === '枚方市' && hr[0].town === '宮之阪2丁目' && hr[0].kind === '建物火災' && hr[0].at === now.toISOString()
  && hr[1].town === '大垣内町2丁目' && hr[1].kind === 'その他火災' && !hr.some(x => x.town === '池之宮2丁目'), JSON.stringify(hr));
const ts = parseSource('<span class="TITLE">ただ今、鶴岡市・三川町で災害は発生しておりません。</span><td>現在管内では災害は発生しておりません。</td>', src('tsuruoka'), now);
ok('鶴岡: 「災害は発生しておりません」は火事にしない', ts.length === 0, JSON.stringify(ts));
results.forEach(r => console.log(`${r.ok ? 'PASS' : 'FAIL'}  ${r.name}${r.detail ? ' — ' + r.detail : ''}`));
process.exit(results.some(r => !r.ok) ? 1 : 0);
