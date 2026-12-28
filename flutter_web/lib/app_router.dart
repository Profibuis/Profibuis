import 'package:go_router/go_router.dart';
import 'features/agents/agents_page.dart';
import 'features/analytics/analytics_page.dart';
import 'features/auth/auth_pages.dart';
import 'features/dashboard/dashboard_page.dart';
import 'features/home/home_page.dart';
import 'features/learning/learning_page.dart';
import 'features/leads/leads_page.dart';
import 'features/legal/legal_pages.dart';
import 'features/onboarding/onboarding_page.dart';
import 'features/settings/settings_page.dart';
import 'features/workflows/workflows_page.dart';

final appRouter = GoRouter(
  initialLocation: '/',
  routes: [
    GoRoute(path: '/', builder: (_, __) => const HomePage()),
    GoRoute(path: '/login', builder: (_, __) => const AuthPage(isSignUp: false)),
    GoRoute(path: '/signup', builder: (_, __) => const AuthPage(isSignUp: true)),
    GoRoute(path: '/dashboard', builder: (_, __) => const DashboardPage()),
    GoRoute(path: '/agents', builder: (_, __) => const AgentsPage()),
    GoRoute(path: '/leads', builder: (_, __) => const LeadsPage()),
    GoRoute(path: '/workflows', builder: (_, __) => const WorkflowsPage()),
    GoRoute(path: '/analytics', builder: (_, __) => const AnalyticsPage()),
    GoRoute(path: '/onboarding', builder: (_, __) => const OnboardingPage()),
    GoRoute(path: '/learning', builder: (_, __) => const LearningPage()),
    GoRoute(path: '/settings', builder: (_, __) => const SettingsPage()),
    GoRoute(path: '/privacy', builder: (_, __) => const LegalTrustPage(docType: 'privacy')),
    GoRoute(path: '/terms', builder: (_, __) => const LegalTrustPage(docType: 'terms')),
    GoRoute(path: '/cookies', builder: (_, __) => const LegalTrustPage(docType: 'cookies')),
    GoRoute(path: '/refunds', builder: (_, __) => const LegalTrustPage(docType: 'refunds')),
    GoRoute(path: '/security', builder: (_, __) => const LegalTrustPage(docType: 'security')),
  ],
);
