import { Platform } from "react-native";

// iOS Simulator shares the Mac's network namespace, so localhost works.
// Android Emulator does NOT — 10.0.2.2 is its special alias back to the
// host machine's localhost. Neither works on a physical device; for that,
// set EXPO_PUBLIC_API_URL in a .env file to your machine's actual LAN IP.
const DEFAULT_BASE_URL = Platform.select({
  ios: "http://localhost:8080",
  android: "http://10.0.2.2:8080",
  default: "http://localhost:8080",
});

export const API_BASE_URL = process.env.EXPO_PUBLIC_API_URL ?? DEFAULT_BASE_URL;
