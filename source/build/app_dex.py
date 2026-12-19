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
    ('invoke-virtual', ['v0', 'v3'], m(WV, 'loadUrl', 'V', STR)),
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

classes = [
    ClassDef(MAIN, ACT, [('web', WV, 0x1)], [main_init, main_create, main_back]),
    ClassDef(CHROME, WCC, [], [chrome_init, chrome_geo]),
    ClassDef(BRIDGE, OBJ, [('act', ACT, 0x1), ('tts', TTS, 0x1)], [bridge_init, bridge_speak, bridge_share, bridge_open], annotation_type=JSI),
]


def build():
    return Dex(classes).build()


if __name__ == '__main__':
    open('classes.dex', 'wb').write(build())
