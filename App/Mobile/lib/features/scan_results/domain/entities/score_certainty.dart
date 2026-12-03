/// How clearly the SVM placed a URL in its chosen category.
///
/// A `LinearSVC` margin is not a probability, so the app shows a plain label
/// instead of the raw number. The bounds follow the SVM geometry rather than
/// a tuned threshold: a margin of 1 is the edge of the model's margin zone,
/// and below 0 no category matched the URL well.
enum ScoreCertainty {
  high(
    label: 'Tinggi',
    level: 3,
    explanation: 'Model cukup jelas mengenali pola tautan ini.',
  ),
  medium(
    label: 'Sedang',
    level: 2,
    explanation: 'Tautan ini dekat batas keputusan model. Tetap periksa alamatnya sebelum membuka.',
  ),
  low(
    label: 'Rendah',
    level: 1,
    explanation: 'Model tidak menemukan pola yang cocok, jadi hasil ini bisa keliru. Gunakan Koreksi hasil bila menurut Anda salah.',
  );

  const ScoreCertainty({
    required this.label,
    required this.level,
    required this.explanation,
  });

  /// Short label, e.g. 'Tinggi'.
  final String label;

  /// Filled segments out of [maxLevel] in the certainty meter.
  final int level;

  /// One or two sentences that say what the label means for the user.
  final String explanation;

  static const maxLevel = 3;

  /// Margin at or above which the URL lies outside the SVM margin zone.
  static const highMargin = 1.0;

  /// Classifies a `LinearSVC` margin for the chosen category.
  static ScoreCertainty fromMargin(double margin) {
    if (margin >= highMargin) return high;
    if (margin >= 0) return medium;
    return low;
  }
}
