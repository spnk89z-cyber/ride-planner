"""Defines the three Java classes of the app as hand-written Dalvik code."""
from dexgen import Dex, ClassDef, Method

PKG = 'Lcom/t30/rideplanner/'
MAIN, CHROME, BRIDGE = PKG + 'MainActivity;', PKG + 'Chrome;', PKG + 'Bridge;'
ACT, WV, WS = 'Landroid/app/Activity;', 'Landroid/webkit/WebView;', 'Landroid/webkit/WebSettings;'
STR, OBJ, CTX = 'Ljava/lang/String;', 'Ljava/lang/Object;', 'Landroid/content/Context;'
WCC, CB = 'Landroid/webkit/WebChromeClient;', 'Landroid/webkit/GeolocationPermissions$Callback;'
TTS, INTENT, URI = 'Landroid/speech/tts/TextToSpeech;', 'Landroid/content/Intent;', 'Landroid/net/Uri;'
WIN, VIEW, BUNDLE = 'Landroid/view/Window;', 'Landroid/view/View;', 'Landroid/os/Bundle;'
JSI = 'Landroid/webkit/JavascriptInterface;'


def m(cls, name, ret, *params):
    return ('m', cls, name, ret, list(params))


def f(cls, name, t):
    return ('f', cls, name, t)


def s(x):
    return ('s', x)


def t(x):
    return ('t', x)


PUB, CONS = 0x1, 0x10000
F_WEB = f(MAIN, 'web', WV)
F_ACT = f(BRIDGE, 'act', ACT)
F_TTS = f(BRIDGE, 'tts', TTS)


def setting(name, *args):
    return ('invoke-virtual', ['v1', 'v2'], m(WS, name, 'V', *args))


main_init = Method(MAIN, '<init>', 'V', [], PUB | CONS, 0, [
    ('invoke-direct', ['p0'], m(ACT, '<init>', 'V')),
    ('return-void',)])

main_create = Method(MAIN, 'onCreate', 'V', [BUNDLE], PUB, 5, [
    ('invoke-super', ['p0', 'p1'], m(ACT, 'onCreate', 'V', BUNDLE)),
    ('new-instance', 'v0', t(WV)),
    ('invoke-direct', ['v0', 'p0'], m(WV, '<init>', 'V', CTX)),
    ('iput-object', 'v0', 'p0', F_WEB),
    ('invoke-virtual', ['v0'], m(WV, 'getSettings', WS)),
    ('move-result-object', 'v1'),
    ('const/4', 'v2', 1),
    setting('setJavaScriptEnabled', 'Z'),
    setting('setDomStorageEnabled', 'Z'),
    setting('setGeolocationEnabled', 'Z'),
    setting('setAllowFileAccess', 'Z'),
    setting('setAllowUniversalAccessFromFileURLs', 'Z'),
    ('const/4', 'v2', 0),
    setting('setMediaPlaybackRequiresUserGesture', 'Z'),
    ('const/16', 'v2', 100),
    setting('setTextZoom', 'I'),
    ('new-instance', 'v3', t(CHROME)),
    ('invoke-direct', ['v3'], m(CHROME, '<init>', 'V')),
    ('invoke-virtual', ['v0', 'v3'], m(WV, 'setWebChromeClient', 'V', WCC)),
    ('new-instance', 'v3', t(BRIDGE)),
    ('invoke-direct', ['v3', 'p0'], m(BRIDGE, '<init>', 'V', ACT)),
    ('const-string', 'v4', s('T30')),
    ('invoke-virtual', ['v0', 'v3', 'v4'], m(WV, 'addJavascriptInterface', 'V', OBJ, STR)),
    ('invoke-virtual', ['p0', 'v0'], m(ACT, 'setContentView', 'V', VIEW)),
    ('invoke-virtual', ['p0'], m(ACT, 'getWindow', WIN)),
    ('move-result-object', 'v3'),
    ('const', 'v2', 0x80000080),  # DRAWS_SYSTEM_BAR_BACKGROUNDS | KEEP_SCREEN_ON
    ('invoke-virtual', ['v3', 'v2'], m(WIN, 'addFlags', 'V', 'I')),
    ('const', 'v2', 0xFF0B3D91),
    ('invoke-virtual', ['v3', 'v2'], m(WIN, 'setStatusBarColor', 'V', 'I')),
    ('const-string', 'v3', s('file:///android_asset/index.html')),
    ('invoke-virtual', ['p0'], m(ACT, 'getIntent', INTENT)),
    ('move-result-object', 'v4'),
    ('if-eqz', 'v4', 'load'),
    ('invoke-virtual', ['v4'], m(INTENT, 'getData', URI)),
    ('move-result-object', 'v4'),
    ('if-eqz', 'v4', 'load'),
    ('invoke-virtual', ['v4'], m(URI, 'getLastPathSegment', STR)),
    ('move-result-object', 'v4'),
    ('if-eqz', 'v4', 'load'),
    ('const-string', 'v2', s('#sc=')),
    ('invoke-virtual', ['v3', 'v2'], m(STR, 'concat', STR, STR)),
    ('move-result-object', 'v3'),
    ('invoke-virtual', ['v3', 'v4'], m(STR, 'concat', STR, STR)),
    ('move-result-object', 'v3'),
    ('label', 'load'),
    ('invoke-virtual', ['v0', 'v3'], m(WV, 'loadUrl', 'V', STR)),
    ('invoke-virtual', ['p0'], m(MAIN, 'shortcuts', 'V')),
    ('const/4', 'v2', 2),
    ('new-array', 'v3', 'v2', t('[' + STR)),
    ('const/4', 'v2', 0),
    ('const-string', 'v4', s('android.permission.ACCESS_FINE_LOCATION')),
    ('aput-object', 'v4', 'v3', 'v2'),
    ('const/4', 'v2', 1),
    ('const-string', 'v4', s('android.permission.ACCESS_COARSE_LOCATION')),
    ('aput-object', 'v4', 'v3', 'v2'),
    ('invoke-virtual', ['p0', 'v3', 'v2'], m(ACT, 'requestPermissions', 'V', '[' + STR, 'I')),
    ('return-void',)])

main_back = Method(MAIN, 'onBackPressed', 'V', [], PUB, 2, [
    ('iget-object', 'v0', 'p0', F_WEB),
    ('invoke-virtual', ['v0'], m(WV, 'canGoBack', 'Z')),
    ('move-result', 'v1'),
    ('if-eqz', 'v1', 'super'),
    ('invoke-virtual', ['v0'], m(WV, 'goBack', 'V')),
    ('return-void',),
    ('label', 'super'),
    ('invoke-super', ['p0'], m(ACT, 'onBackPressed', 'V')),
    ('return-void',)])

SM, SIB, ICON, AL = 'Landroid/content/pm/ShortcutManager;', 'Landroid/content/pm/ShortcutInfo$Builder;', 'Landroid/graphics/drawable/Icon;', 'Ljava/util/ArrayList;'
SI, CS = 'Landroid/content/pm/ShortcutInfo;', 'Ljava/lang/CharSequence;'
SHORTCUTS = [('home', 'Ride home', 'Ride home'), ('charger', 'Nearest charger', 'Nearest charger or fuel'), ('choose', 'Choose on map', 'Choose a spot on the map'), ('voice', 'Voice search', 'Say where to ride')]


def one_shortcut(sid, short, long_):
    return [
        ('const-string', 'v2', s('rideplanner://sc/' + sid)),
        ('invoke-static', ['v2'], m(URI, 'parse', URI, STR)),
        ('move-result-object', 'v2'),
        ('new-instance', 'v3', t(INTENT)),
        ('const-string', 'v4', s('android.intent.action.VIEW')),
        ('invoke-direct', ['v3', 'v4', 'v2'], m(INTENT, '<init>', 'V', STR, URI)),
        ('const-string', 'v2', s('com.t30.rideplanner')),
        ('const-string', 'v4', s('com.t30.rideplanner.MainActivity')),
        ('invoke-virtual', ['v3', 'v2', 'v4'], m(INTENT, 'setClassName', INTENT, STR, STR)),
        ('const', 'v2', 0x10008000),
        ('invoke-virtual', ['v3', 'v2'], m(INTENT, 'addFlags', INTENT, 'I')),
        ('new-instance', 'v4', t(SIB)),
        ('const-string', 'v2', s(sid)),
        ('invoke-direct', ['v4', 'p0', 'v2'], m(SIB, '<init>', 'V', CTX, STR)),
        ('const-string', 'v2', s(short)),
        ('invoke-virtual', ['v4', 'v2'], m(SIB, 'setShortLabel', SIB, CS)),
        ('const-string', 'v2', s(long_)),
        ('invoke-virtual', ['v4', 'v2'], m(SIB, 'setLongLabel', SIB, CS)),
        ('const', 'v2', 0x7f010000),
        ('invoke-static', ['p0', 'v2'], m(ICON, 'createWithResource', ICON, CTX, 'I')),
        ('move-result-object', 'v2'),
        ('invoke-virtual', ['v4', 'v2'], m(SIB, 'setIcon', SIB, ICON)),
        ('invoke-virtual', ['v4', 'v3'], m(SIB, 'setIntent', SIB, INTENT)),
        ('invoke-virtual', ['v4'], m(SIB, 'build', SI)),
        ('move-result-object', 'v2'),
        ('invoke-virtual', ['v1', 'v2'], m(AL, 'add', 'Z', OBJ)),
    ]


main_shortcuts = Method(MAIN, 'shortcuts', 'V', [], PUB, 5, [
    ('label', 'ts'),
    ('const-string', 'v0', s('shortcut')),
    ('invoke-virtual', ['p0', 'v0'], m(ACT, 'getSystemService', OBJ, STR)),
    ('move-result-object', 'v0'),
    ('if-eqz', 'v0', 'te'),
    ('check-cast', 'v0', t(SM)),
    ('new-instance', 'v1', t(AL)),
    ('invoke-direct', ['v1'], m(AL, '<init>', 'V')),
    ] + sum([one_shortcut(*x) for x in SHORTCUTS], []) + [
    ('invoke-virtual', ['v0', 'v1'], m(SM, 'setDynamicShortcuts', 'Z', 'Ljava/util/List;')),
    ('label', 'te'),
    ('return-void',),
    ('label', 'h'),
    ('move-exception', 'v0'),
    ('return-void',)], tries=('ts', 'te', 'h'))

main_result = Method(MAIN, 'onActivityResult', 'V', ['I', 'I', INTENT], PUB, 3, [
    ('label', 'ts'),
    ('if-eqz', 'p3', 'te'),
    ('const-string', 'v0', s('android.speech.extra.RESULTS')),
    ('invoke-virtual', ['p3', 'v0'], m(INTENT, 'getStringArrayListExtra', AL, STR)),
    ('move-result-object', 'v0'),
    ('if-eqz', 'v0', 'te'),
    ('const/4', 'v1', 0),
    ('invoke-virtual', ['v0', 'v1'], m(AL, 'get', OBJ, 'I')),
    ('move-result-object', 'v0'),
    ('check-cast', 'v0', t(STR)),
    ('invoke-static', ['v0'], m('Lorg/json/JSONObject;', 'quote', STR, STR)),
    ('move-result-object', 'v0'),
    ('const-string', 'v1', s('window.rpVoice&&rpVoice(')),
    ('invoke-virtual', ['v1', 'v0'], m(STR, 'concat', STR, STR)),
    ('move-result-object', 'v1'),
    ('const-string', 'v0', s(')')),
    ('invoke-virtual', ['v1', 'v0'], m(STR, 'concat', STR, STR)),
    ('move-result-object', 'v1'),
    ('iget-object', 'v0', 'p0', F_WEB),
    ('const/4', 'v2', 0),
    ('invoke-virtual', ['v0', 'v1', 'v2'], m(WV, 'evaluateJavascript', 'V', STR, 'Landroid/webkit/ValueCallback;')),
    ('label', 'te'),
    ('return-void',),
    ('label', 'h'),
    ('move-exception', 'v0'),
    ('return-void',)], tries=('ts', 'te', 'h'))

chrome_init = Method(CHROME, '<init>', 'V', [], PUB | CONS, 0, [
    ('invoke-direct', ['p0'], m(WCC, '<init>', 'V')),
    ('return-void',)])

chrome_geo = Method(CHROME, 'onGeolocationPermissionsShowPrompt', 'V', [STR, CB], PUB, 2, [
    ('const/4', 'v0', 1),
    ('const/4', 'v1', 0),
    ('invoke-interface', ['p2', 'p1', 'v0', 'v1'], m(CB, 'invoke', 'V', STR, 'Z', 'Z')),
    ('return-void',)])

bridge_init = Method(BRIDGE, '<init>', 'V', [ACT], PUB | CONS, 2, [
    ('invoke-direct', ['p0'], m(OBJ, '<init>', 'V')),
    ('iput-object', 'p1', 'p0', F_ACT),
    ('new-instance', 'v0', t(TTS)),
    ('const/4', 'v1', 0),
    ('invoke-direct', ['v0', 'p1', 'v1'], m(TTS, '<init>', 'V', CTX, 'Landroid/speech/tts/TextToSpeech$OnInitListener;')),
    ('iput-object', 'v0', 'p0', F_TTS),
    ('return-void',)])

bridge_speak = Method(BRIDGE, 'speak', 'V', [STR], PUB, 3, [
    ('label', 'ts'),
    ('iget-object', 'v0', 'p0', F_TTS),
    ('const/4', 'v1', 0),
    ('const/4', 'v2', 0),
    ('invoke-virtual', ['v0', 'p1', 'v1', 'v2', 'v2'], m(TTS, 'speak', 'I', 'Ljava/lang/CharSequence;', 'I', BUNDLE, STR)),
    ('label', 'te'),
    ('return-void',),
    ('label', 'h'),
    ('move-exception', 'v0'),
    ('return-void',)], annotate=True, tries=('ts', 'te', 'h'))

bridge_share = Method(BRIDGE, 'share', 'V', [STR], PUB, 2, [
    ('label', 'ts'),
    ('new-instance', 'v0', t(INTENT)),
    ('const-string', 'v1', s('android.intent.action.SEND')),
    ('invoke-direct', ['v0', 'v1'], m(INTENT, '<init>', 'V', STR)),
    ('const-string', 'v1', s('text/plain')),
    ('invoke-virtual', ['v0', 'v1'], m(INTENT, 'setType', INTENT, STR)),
    ('const-string', 'v1', s('android.intent.extra.TEXT')),
    ('invoke-virtual', ['v0', 'v1', 'p1'], m(INTENT, 'putExtra', INTENT, STR, STR)),
    ('const/4', 'v1', 0),
    ('invoke-static', ['v0', 'v1'], m(INTENT, 'createChooser', INTENT, INTENT, 'Ljava/lang/CharSequence;')),
    ('move-result-object', 'v0'),
    ('iget-object', 'v1', 'p0', F_ACT),
    ('invoke-virtual', ['v1', 'v0'], m(ACT, 'startActivity', 'V', INTENT)),
    ('label', 'te'),
    ('return-void',),
    ('label', 'h'),
    ('move-exception', 'v0'),
    ('return-void',)], annotate=True, tries=('ts', 'te', 'h'))

bridge_open = Method(BRIDGE, 'open', 'V', [STR], PUB, 3, [
    ('label', 'ts'),
    ('invoke-static', ['p1'], m(URI, 'parse', URI, STR)),
    ('move-result-object', 'v0'),
    ('new-instance', 'v1', t(INTENT)),
    ('const-string', 'v2', s('android.intent.action.VIEW')),
    ('invoke-direct', ['v1', 'v2', 'v0'], m(INTENT, '<init>', 'V', STR, URI)),
    ('iget-object', 'v2', 'p0', F_ACT),
    ('invoke-virtual', ['v2', 'v1'], m(ACT, 'startActivity', 'V', INTENT)),
    ('label', 'te'),
    ('return-void',),
    ('label', 'h'),
    ('move-exception', 'v0'),
    ('return-void',)], annotate=True, tries=('ts', 'te', 'h'))

bridge_lang = Method(BRIDGE, 'lang', 'V', [STR], PUB, 2, [
    ('label', 'ts'),
    ('invoke-static', ['p1'], m('Ljava/util/Locale;', 'forLanguageTag', 'Ljava/util/Locale;', STR)),
    ('move-result-object', 'v0'),
    ('iget-object', 'v1', 'p0', F_TTS),
    ('invoke-virtual', ['v1', 'v0'], m(TTS, 'setLanguage', 'I', 'Ljava/util/Locale;')),
    ('label', 'te'),
    ('return-void',),
    ('label', 'h'),
    ('move-exception', 'v0'),
    ('return-void',)], annotate=True, tries=('ts', 'te', 'h'))

DM, REQ, RECV = 'Landroid/app/DownloadManager;', 'Landroid/app/DownloadManager$Request;', PKG + 'Recv;'
BR, IFL, CS = 'Landroid/content/BroadcastReceiver;', 'Landroid/content/IntentFilter;', 'Ljava/lang/CharSequence;'
APKMIME = 'application/vnd.android.package-archive'

bridge_update = Method(BRIDGE, 'update', 'V', [STR], PUB, 6, [
    ('const-string', 'v0', s('https://spnk89z-cyber.github.io/ride-planner/downloads/RidePlanner.apk')),
    ('invoke-virtual', ['v0', 'p1'], m(STR, 'equals', 'Z', OBJ)),
    ('move-result', 'v1'),
    ('if-eqz', 'v1', 'denied'),
    ('label', 'ts'),
    ('iget-object', 'v0', 'p0', F_ACT),
    ('const-string', 'v1', s('download')),
    ('invoke-virtual', ['v0', 'v1'], m(ACT, 'getSystemService', OBJ, STR)),
    ('move-result-object', 'v2'),
    ('check-cast', 'v2', t(DM)),
    ('invoke-static', ['p1'], m(URI, 'parse', URI, STR)),
    ('move-result-object', 'v1'),
    ('new-instance', 'v3', t(REQ)),
    ('invoke-direct', ['v3', 'v1'], m(REQ, '<init>', 'V', URI)),
    ('const-string', 'v1', s(APKMIME)),
    ('invoke-virtual', ['v3', 'v1'], m(REQ, 'setMimeType', REQ, STR)),
    ('const-string', 'v1', s('Ride Planner update')),
    ('invoke-virtual', ['v3', 'v1'], m(REQ, 'setTitle', REQ, CS)),
    ('const/4', 'v1', 1),
    ('invoke-virtual', ['v3', 'v1'], m(REQ, 'setNotificationVisibility', REQ, 'I')),
    ('const-string', 'v1', s('Download')),
    ('const-string', 'v4', s('RidePlanner-update.apk')),
    ('invoke-virtual', ['v3', 'v0', 'v1', 'v4'], m(REQ, 'setDestinationInExternalFilesDir', REQ, CTX, STR, STR)),
    ('new-instance', 'v1', t(RECV)),
    ('invoke-direct', ['v1'], m(RECV, '<init>', 'V')),
    ('new-instance', 'v4', t(IFL)),
    ('const-string', 'v5', s('android.intent.action.DOWNLOAD_COMPLETE')),
    ('invoke-direct', ['v4', 'v5'], m(IFL, '<init>', 'V', STR)),
    ('invoke-virtual', ['v0', 'v1', 'v4'], m(ACT, 'registerReceiver', INTENT, BR, IFL)),
    ('invoke-virtual', ['v2', 'v3'], m(DM, 'enqueue', 'J', REQ)),
    ('move-result-wide', 'v4'),
    ('label', 'te'),
    ('return-void',),
    ('label', 'h'),
    ('move-exception', 'v0'),
    ('return-void',),
    ('label', 'denied'),
    ('return-void',)], annotate=True, tries=('ts', 'te', 'h'))

bridge_voice = Method(BRIDGE, 'voice', 'V', [STR], PUB, 4, [
    ('label', 'ts'),
    ('new-instance', 'v0', t(INTENT)),
    ('const-string', 'v1', s('android.speech.action.RECOGNIZE_SPEECH')),
    ('invoke-direct', ['v0', 'v1'], m(INTENT, '<init>', 'V', STR)),
    ('const-string', 'v1', s('android.speech.extra.LANGUAGE_MODEL')),
    ('const-string', 'v2', s('free_form')),
    ('invoke-virtual', ['v0', 'v1', 'v2'], m(INTENT, 'putExtra', INTENT, STR, STR)),
    ('const-string', 'v1', s('android.speech.extra.LANGUAGE')),
    ('invoke-virtual', ['v0', 'v1', 'p1'], m(INTENT, 'putExtra', INTENT, STR, STR)),
    ('const-string', 'v1', s('android.speech.extra.PROMPT')),
    ('const-string', 'v2', s('Where do you want to ride?')),
    ('invoke-virtual', ['v0', 'v1', 'v2'], m(INTENT, 'putExtra', INTENT, STR, STR)),
    ('iget-object', 'v1', 'p0', F_ACT),
    ('const/4', 'v2', 7),
    ('invoke-virtual', ['v1', 'v0', 'v2'], m(ACT, 'startActivityForResult', 'V', INTENT, 'I')),
    ('label', 'te'),
    ('return-void',),
    ('label', 'h'),
    ('move-exception', 'v0'),
    ('return-void',)], annotate=True, tries=('ts', 'te', 'h'))

# Only emitted when the compiled scanner DEX is packaged. Launches a native
# screen; no scan, connect or read can be triggered from web content.
bridge_ble = Method(BRIDGE, 'openBluetooth', 'V', [], PUB, 4, [
    ('label', 'ts'),
    ('new-instance', 'v0', t(INTENT)),
    ('invoke-direct', ['v0'], m(INTENT, '<init>', 'V')),
    ('const-string', 'v1', s('com.t30.rideplanner')),
    ('const-string', 'v2', s('com.t30.rideplanner.BleDiagnosticActivity')),
    ('invoke-virtual', ['v0', 'v1', 'v2'], m(INTENT, 'setClassName', INTENT, STR, STR)),
    ('iget-object', 'v3', 'p0', F_ACT),
    ('invoke-virtual', ['v3', 'v0'], m(ACT, 'startActivity', 'V', INTENT)),
    ('label', 'te'),
    ('return-void',),
    ('label', 'h'),
    ('move-exception', 'v0'),
    ('return-void',)], annotate=True, tries=('ts', 'te', 'h'))

recv_init = Method(RECV, '<init>', 'V', [], PUB | CONS, 0, [
    ('invoke-direct', ['p0'], m(BR, '<init>', 'V')),
    ('return-void',)])

recv_on = Method(RECV, 'onReceive', 'V', [CTX, INTENT], PUB, 5, [
    ('label', 'ts'),
    ('const-string', 'v0', s('extra_download_id')),
    ('const-wide/16', 'v1', -1),
    ('invoke-virtual', ['p2', 'v0', 'v1', 'v2'], m(INTENT, 'getLongExtra', 'J', STR, 'J')),
    ('move-result-wide', 'v1'),
    ('const-string', 'v0', s('download')),
    ('invoke-virtual', ['p1', 'v0'], m(CTX, 'getSystemService', OBJ, STR)),
    ('move-result-object', 'v3'),
    ('check-cast', 'v3', t(DM)),
    ('invoke-virtual', ['v3', 'v1', 'v2'], m(DM, 'getUriForDownloadedFile', URI, 'J')),
    ('move-result-object', 'v3'),
    ('if-eqz', 'v3', 'te'),
    ('new-instance', 'v0', t(INTENT)),
    ('const-string', 'v4', s('android.intent.action.VIEW')),
    ('invoke-direct', ['v0', 'v4'], m(INTENT, '<init>', 'V', STR)),
    ('const-string', 'v4', s(APKMIME)),
    ('invoke-virtual', ['v0', 'v3', 'v4'], m(INTENT, 'setDataAndType', INTENT, URI, STR)),
    ('const', 'v4', 0x10000001),
    ('invoke-virtual', ['v0', 'v4'], m(INTENT, 'addFlags', INTENT, 'I')),
    ('invoke-virtual', ['p1', 'v0'], m(CTX, 'startActivity', 'V', INTENT)),
    ('label', 'te'),
    ('return-void',),
    ('label', 'h'),
    ('move-exception', 'v0'),
    ('return-void',)], tries=('ts', 'te', 'h'))

classes = [
    ClassDef(MAIN, ACT, [('web', WV, 0x1)], [main_init, main_create, main_back, main_shortcuts, main_result]),
    ClassDef(CHROME, WCC, [], [chrome_init, chrome_geo]),
    ClassDef(BRIDGE, OBJ, [('act', ACT, 0x1), ('tts', TTS, 0x1)], [bridge_init, bridge_speak, bridge_share, bridge_open, bridge_lang, bridge_update, bridge_voice], annotation_type=JSI),
    ClassDef(RECV, BR, [], [recv_init, recv_on]),
]


def for_app(method, app_id):
    """Point a method's explicit intents at the installed application ID. Class names stay the same."""
    code = [tuple(s(app_id) if x == s('com.t30.rideplanner') else x for x in ins) for ins in method.code]
    return Method(method.cls, method.name, method.ret, method.params, method.flags, method.locals, code, method.annotate, method.tries)


def with_backup(method):
    """Register the compiled backup bridge just before the page loads."""
    at = method.code.index(('label', 'load')) + 1
    attach = ('invoke-static', ['p0', 'v0'], m(PKG + 'BackupBridge;', 'attach', 'V', ACT, WV))
    return Method(method.cls, method.name, method.ret, method.params, method.flags, method.locals, method.code[:at] + [attach] + method.code[at:], method.annotate, method.tries)


def build(with_ble=False, app_id='com.t30.rideplanner'):
    if not with_ble:
        return Dex(classes).build()
    candidate = list(classes)
    candidate[0] = ClassDef(MAIN, ACT, [('web', WV, 0x1)], [main_init, with_backup(main_create), main_back, for_app(main_shortcuts, app_id), main_result])
    candidate[2] = ClassDef(BRIDGE, OBJ, [('act', ACT, 0x1), ('tts', TTS, 0x1)],
        [bridge_init, bridge_speak, bridge_share, bridge_open, bridge_lang, bridge_update, bridge_voice, for_app(bridge_ble, app_id)], annotation_type=JSI)
    return Dex(candidate).build()


if __name__ == '__main__':
    open('classes.dex', 'wb').write(build())
