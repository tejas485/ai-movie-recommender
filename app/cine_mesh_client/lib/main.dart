import 'package:flutter/material.dart';

import 'features/screens/movie_chat_screen.dart';

const Color cinemaBackground = Color(0xFF080B14);
const Color cinemaSurface = Color(0xFF121827);
const Color cinemaAccent = Color(0xFF8B5CF6);
const Color cinemaCyan = Color(0xFF22D3EE);

void main() {
  runApp(const CinemaMeshApp());
}

class CinemaMeshApp extends StatelessWidget {
  const CinemaMeshApp({super.key});

  @override
  Widget build(BuildContext context) {
    final colorScheme = ColorScheme.fromSeed(
      seedColor: cinemaAccent,
      brightness: Brightness.dark,
      surface: cinemaSurface,
    );

    return MaterialApp(
      title: 'Cinema AI Mesh',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        brightness: Brightness.dark,
        colorScheme: colorScheme,
        scaffoldBackgroundColor: cinemaBackground,
        fontFamily: 'Roboto',
        appBarTheme: const AppBarTheme(
          backgroundColor: cinemaBackground,
          foregroundColor: Colors.white,
          centerTitle: false,
          elevation: 0,
        ),
        inputDecorationTheme: InputDecorationTheme(
          filled: true,
          fillColor: cinemaSurface,
          hintStyle: const TextStyle(color: Colors.white38),
          border: OutlineInputBorder(
            borderRadius: BorderRadius.circular(16),
            borderSide: BorderSide.none,
          ),
          enabledBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(16),
            borderSide: const BorderSide(color: Colors.white10),
          ),
          focusedBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(16),
            borderSide: const BorderSide(color: cinemaAccent, width: 1.5),
          ),
        ),
        elevatedButtonTheme: ElevatedButtonThemeData(
          style: ElevatedButton.styleFrom(
            backgroundColor: cinemaAccent,
            foregroundColor: Colors.white,
            minimumSize: const Size.fromHeight(54),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(16),
            ),
            textStyle: const TextStyle(fontWeight: FontWeight.w700),
          ),
        ),
      ),
      home: const WalletAuthWrapper(),
    );
  }
}

class WalletAuthWrapper extends StatefulWidget {
  const WalletAuthWrapper({super.key});

  @override
  State<WalletAuthWrapper> createState() => _WalletAuthWrapperState();
}

class _WalletAuthWrapperState extends State<WalletAuthWrapper> {
  final TextEditingController _apiKeyController = TextEditingController();
  bool _isConnecting = false;
  bool _hideApiKey = true;

  @override
  void dispose() {
    _apiKeyController.dispose();
    super.dispose();
  }

  void _startCinemaSession() {
    final apiKey = _apiKeyController.text.trim();

    if (apiKey.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Enter your Gemini API key to continue.'),
        ),
      );
      return;
    }

    setState(() => _isConnecting = true);

    // This is a demo session entry, not a real Web3 wallet connection.
    Future.delayed(const Duration(milliseconds: 500), () {
      if (!mounted) return;

      Navigator.of(context).pushReplacement(
        MaterialPageRoute(
          builder: (_) => MovieChatScreen(
            userWalletAddress: 'Demo session',
            userGeminiApiKey: apiKey,
          ),
        ),
      );
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        decoration: const BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
            colors: [
              Color(0xFF17142B),
              cinemaBackground,
              Color(0xFF071722),
            ],
          ),
        ),
        child: SafeArea(
          child: Center(
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(24),
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 480),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Container(
                      height: 92,
                      width: 92,
                      alignment: Alignment.center,
                      decoration: BoxDecoration(
                        gradient: const LinearGradient(
                          colors: [cinemaAccent, cinemaCyan],
                        ),
                        borderRadius: BorderRadius.circular(28),
                        boxShadow: const [
                          BoxShadow(
                            color: Color(0x448B5CF6),
                            blurRadius: 32,
                            spreadRadius: 2,
                          ),
                        ],
                      ),
                      child: const Icon(
                        Icons.movie_filter_rounded,
                        size: 48,
                        color: Colors.white,
                      ),
                    ),
                    const SizedBox(height: 28),
                    const Text(
                      'CINEMA AI MESH',
                      textAlign: TextAlign.center,
                      style: TextStyle(
                        fontSize: 13,
                        letterSpacing: 4,
                        color: cinemaCyan,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    const SizedBox(height: 12),
                    const Text(
                      'Your next favorite\nmovie is out there.',
                      textAlign: TextAlign.center,
                      style: TextStyle(
                        fontSize: 34,
                        height: 1.15,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    const SizedBox(height: 14),
                    const Text(
                      'Tell the AI what you feel like watching. '
                      'Discover films by mood, story, genre, and more.',
                      textAlign: TextAlign.center,
                      style: TextStyle(
                        color: Colors.white60,
                        height: 1.5,
                        fontSize: 15,
                      ),
                    ),
                    const SizedBox(height: 34),
                    Container(
                      padding: const EdgeInsets.all(22),
                      decoration: BoxDecoration(
                        color: Colors.white.withValues(alpha: 0.045),
                        borderRadius: BorderRadius.circular(24),
                        border: Border.all(color: Colors.white12),
                      ),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          const Text(
                            'Start your session',
                            style: TextStyle(
                              fontSize: 19,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                          const SizedBox(height: 8),
                          const Text(
                            'Your Gemini key is sent to your configured backend '
                            'for recommendation requests.',
                            style: TextStyle(
                              color: Colors.white54,
                              fontSize: 12,
                              height: 1.4,
                            ),
                          ),
                          const SizedBox(height: 18),
                          TextField(
                            controller: _apiKeyController,
                            obscureText: _hideApiKey,
                            autocorrect: false,
                            enableSuggestions: false,
                            decoration: InputDecoration(
                              hintText: 'Gemini API key',
                              prefixIcon: const Icon(Icons.key_rounded),
                              suffixIcon: IconButton(
                                tooltip: _hideApiKey ? 'Show key' : 'Hide key',
                                icon: Icon(
                                  _hideApiKey
                                      ? Icons.visibility_outlined
                                      : Icons.visibility_off_outlined,
                                ),
                                onPressed: () {
                                  setState(() => _hideApiKey = !_hideApiKey);
                                },
                              ),
                            ),
                            onSubmitted: (_) => _startCinemaSession(),
                          ),
                          const SizedBox(height: 18),
                          ElevatedButton.icon(
                            onPressed:
                                _isConnecting ? null : _startCinemaSession,
                            icon: _isConnecting
                                ? const SizedBox(
                                    height: 18,
                                    width: 18,
                                    child: CircularProgressIndicator(
                                      strokeWidth: 2,
                                    ),
                                  )
                                : const Icon(Icons.auto_awesome_rounded),
                            label: Text(
                              _isConnecting
                                  ? 'Starting session...'
                                  : 'Enter Cinema Mesh',
                            ),
                          ),
                          const SizedBox(height: 12),
                          const Text(
                            'Demo UI • Wallet connection is not enabled yet',
                            textAlign: TextAlign.center,
                            style: TextStyle(
                              color: Colors.white38,
                              fontSize: 11,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
