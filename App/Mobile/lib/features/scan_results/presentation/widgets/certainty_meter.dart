import 'package:flutter/material.dart';

import '../../../../theme/app_colors.dart';
import '../../domain/entities/score_certainty.dart';

/// Color for a certainty label. A clear result keeps the category's color, a
/// borderline one turns amber, and an unreliable one fades to muted.
Color certaintyColor(
  BuildContext context,
  ScoreCertainty certainty,
  Color categoryColor,
) => switch (certainty) {
  ScoreCertainty.high => categoryColor,
  ScoreCertainty.medium => context.colors.warning,
  ScoreCertainty.low => context.colors.muted,
};

/// Three segments and a label, e.g. ■■□ Sedang.
class CertaintyMeter extends StatelessWidget {
  const CertaintyMeter({
    super.key,
    required this.certainty,
    required this.color,
  });

  final ScoreCertainty certainty;
  final Color color;

  @override
  Widget build(BuildContext context) => Semantics(
    label: 'Kepastian hasil ${certainty.label.toLowerCase()}',
    excludeSemantics: true,
    child: Row(
      children: [
        for (var i = 0; i < ScoreCertainty.maxLevel; i++) ...[
          if (i > 0) const SizedBox(width: 3),
          Container(
            width: 14,
            height: 6,
            decoration: BoxDecoration(
              color: i < certainty.level ? color : context.colors.line,
              borderRadius: BorderRadius.circular(3),
            ),
          ),
        ],
        const SizedBox(width: 8),
        Flexible(
          child: Text(
            certainty.label,
            style: TextStyle(
              color: color,
              fontSize: 17,
              fontWeight: FontWeight.w600,
            ),
          ),
        ),
      ],
    ),
  );
}
