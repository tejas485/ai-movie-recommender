import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../models/movie_model.dart';
import '../services/recommendation_service.dart';
import '../widgets/chat_bubble_widget.dart';
import '../widgets/message_input_bar_widget.dart';
import '../widgets/movie_carousel_widget.dart';

class MovieChatScreen extends StatefulWidget {
  final String userWalletAddress;
  final String userGeminiApiKey;

  const MovieChatScreen({
    super.key,
    required this.userWalletAddress,
    required this.userGeminiApiKey,
  });

  @override
  State<MovieChatScreen> createState() => _MovieChatScreenState();
}

class _MovieChatScreenState extends State<MovieChatScreen> {
  final List<Map<String, String>> _chatHistory = [];
  final TextEditingController _messageController = TextEditingController();
  final RecommendationService _recommendationService = RecommendationService();

  List<Movie> _recommendedMovies = [];
  bool _isLoading = false;

  @override
  void initState() {
    super.initState();
    _chatHistory.add({
      'role': 'model',
      'content':
          'Welcome to Cinema Mesh ✨\nTell me what you’re in the mood for — '
          'a mind-bending thriller, a feel-good weekend movie, or something '
          'completely unexpected.',
    });
  }

  @override
  void dispose() {
    _messageController.dispose();
    super.dispose();
  }

  Future<void> _handleSubmittedMessage() async {
    final userText = _messageController.text.trim();
    if (userText.isEmpty || _isLoading) return;

    setState(() {
      _chatHistory.add({'role': 'user', 'content': userText});
      _messageController.clear();
      _isLoading = true;
      _recommendedMovies = [];
    });

    try {
      final results = await _recommendationService.fetchRecommendations(
        chatHistory: List<Map<String, String>>.from(_chatHistory),
        userQuery: userText,
        geminiApiKey: widget.userGeminiApiKey,
      );

      if (!mounted) return;

      setState(() {
        _recommendedMovies = results;
        _chatHistory.add({
          'role': 'model',
          'content': results.isNotEmpty
              ? 'I found ${results.length} movies that may fit your vibe. '
                  'Scroll through your matches below 🎬'
              : 'I couldn’t find a close match this time. Try another mood, '
                  'genre, or story detail.',
        });
      });
    } catch (error) {
      if (!mounted) return;

      setState(() {
        _chatHistory.add({
          'role': 'model',
          'content': 'The recommendation request failed.\n$error',
        });
      });
    } finally {
      if (mounted) {
        setState(() => _isLoading = false);
      }
    }
  }

  Future<void> _launchMovieUrl(String urlString) async {
    if (urlString.trim().isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('No movie homepage is available.')),
      );
      return;
    }

    final Uri? uri = Uri.tryParse(urlString);
    if (uri == null || !uri.hasScheme) return;

    final launched = await launchUrl(
      uri,
      mode: LaunchMode.externalApplication,
    );

    if (!launched && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Could not open this movie link.')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Row(
          children: [
            Container(
              height: 36,
              width: 36,
              decoration: BoxDecoration(
                gradient: const LinearGradient(
                  colors: [Color(0xFF7653E8), Color(0xFF22D3EE)],
                ),
                borderRadius: BorderRadius.circular(11),
              ),
              child: const Icon(
                Icons.movie_filter_rounded,
                color: Colors.white,
                size: 21,
              ),
            ),
            const SizedBox(width: 11),
            const Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Cinema Mesh',
                  style: TextStyle(fontSize: 16, fontWeight: FontWeight.w800),
                ),
                Text(
                  'AI MOVIE DISCOVERY',
                  style: TextStyle(
                    fontSize: 9,
                    letterSpacing: 1.6,
                    color: Colors.white54,
                  ),
                ),
              ],
            ),
          ],
        ),
        actions: [
          Container(
            margin: const EdgeInsets.only(right: 14),
            padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
            decoration: BoxDecoration(
              color: const Color(0xFF22D3EE).withValues(alpha: 0.10),
              borderRadius: BorderRadius.circular(20),
              border: Border.all(
                color: const Color(0xFF22D3EE).withValues(alpha: 0.25),
              ),
            ),
            child: const Row(
              children: [
                Icon(Icons.circle, size: 7, color: Color(0xFF22D3EE)),
                SizedBox(width: 6),
                Text(
                  'AI SESSION',
                  style: TextStyle(
                    fontSize: 9,
                    letterSpacing: 1,
                    color: Color(0xFF22D3EE),
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
      body: Column(
        children: [
          Expanded(
            child: ListView.builder(
              padding: const EdgeInsets.fromLTRB(18, 16, 18, 20),
              itemCount: _chatHistory.length,
              itemBuilder: (context, index) {
                return ChatBubble(message: _chatHistory[index]);
              },
            ),
          ),
          if (_isLoading)
            const Padding(
              padding: EdgeInsets.fromLTRB(18, 0, 18, 14),
              child: Row(
                children: [
                  SizedBox(
                    width: 16,
                    height: 16,
                    child: CircularProgressIndicator(strokeWidth: 2),
                  ),
                  SizedBox(width: 10),
                  Text(
                    'Searching the movie mesh...',
                    style: TextStyle(color: Colors.white54, fontSize: 12),
                  ),
                ],
              ),
            ),
          MovieCarousel(
            movies: _recommendedMovies,
            onMovieTap: _launchMovieUrl,
          ),
          MessageInputBar(
            controller: _messageController,
            onSend: _handleSubmittedMessage,
            isLoading: _isLoading,
          ),
        ],
      ),
    );
  }
}
