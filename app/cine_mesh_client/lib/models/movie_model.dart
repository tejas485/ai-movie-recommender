class Movie {
  final int id;
  final String title;
  final String genres;
  final String overview;
  final String tagline;
  final String posterPath;
  final double voteAverage;
  final int runtime;
  final String homepage;

  const Movie({
    required this.id,
    required this.title,
    required this.genres,
    required this.overview,
    required this.tagline,
    required this.posterPath,
    required this.voteAverage,
    required this.runtime,
    required this.homepage,
  });

  factory Movie.fromJson(Map<String, dynamic> json) {
    final rawPoster = (json['poster_path'] ?? '').toString();

    return Movie(
      id: (json['id'] as num?)?.toInt() ?? 0,
      title: (json['title'] ?? 'Unknown title').toString(),
      genres: (json['genres'] ?? '').toString(),
      overview: (json['overview'] ?? '').toString(),
      tagline: (json['tagline'] ?? '').toString(),
      posterPath: rawPoster.isNotEmpty
          ? (rawPoster.startsWith('http')
              ? rawPoster
              : 'https://image.tmdb.org/t/p/w500$rawPoster')
          : '',
      voteAverage: (json['vote_average'] as num?)?.toDouble() ?? 0.0,
      runtime: (json['runtime'] as num?)?.toInt() ?? 0,
      homepage: (json['homepage'] ?? '').toString(),
    );
  }
}
