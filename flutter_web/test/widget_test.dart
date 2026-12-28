import 'package:flutter_test/flutter_test.dart';
import 'package:profibuis_web/core/models/profibuis_models.dart';
import 'package:profibuis_web/core/theme/profibuis_theme.dart';

void main() {
  test('Profibuis theme and models initialize cleanly', () {
    final dark = ProfibuisTheme.darkTheme();
    expect(dark.scaffoldBackgroundColor, ProfibuisColors.obsidian);

    const agent = AgentProfile(
      id: 'SectorMorphAgent',
      name: 'SectorMorphAgent',
      displayName: 'Profibuis Morph™',
      roleTitle: '60s Sector Architect',
      description: 'Adapts pipelines in 60s.',
      avatarKey: 'morph',
      isActive: true,
    );
    expect(agent.displayName, 'Profibuis Morph™');
  });
}
