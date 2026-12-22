// Runs only inside the iOS / Android shell.
export function isNative() {
  return Boolean(window.Capacitor?.isNativePlatform?.());
}

export async function setupNative({ onBack }) {
  if (!isNative()) return { ready() {} };
  const { App, StatusBar, Style, SplashScreen } = await import("../vendor/native.js");

  StatusBar.setStyle({ style: Style.Dark }).catch(() => {});
  App.addListener("backButton", () => {
    if (!onBack()) App.minimizeApp();
  });

  return { ready: () => SplashScreen.hide().catch(() => {}) };
}
