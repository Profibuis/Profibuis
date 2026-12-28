import 'dart:convert';
import 'dart:typed_data';
import 'package:http/http.dart' as http;
import 'package:supabase_flutter/supabase_flutter.dart';
import '../config/app_config.dart';
import '../models/profibuis_models.dart';

class ProfibuisService {
  ProfibuisService._();
  static final ProfibuisService instance = ProfibuisService._();

  SupabaseClient get sb => Supabase.instance.client;
  User? get currentUser => sb.auth.currentUser;

  // --- AUTH ---
  Future<AuthResponse> signIn(String email, String password) {
    return sb.auth.signInWithPassword(email: email.trim(), password: password);
  }

  Future<AuthResponse> signUp({
    required String email,
    required String password,
    required String fullName,
  }) {
    return sb.auth.signUp(
      email: email.trim(),
      password: password,
      data: {'full_name': fullName.trim()},
    );
  }

  Future<void> resetPassword(String email) {
    return sb.auth.resetPasswordForEmail(email.trim());
  }

  Future<void> signOut() => sb.auth.signOut();

  // --- ORG & WORKSPACE CONTEXT ---
  Future<Map<String, String>?> getActiveContext() async {
    final user = currentUser;
    if (user == null) return null;
    final memberships = await sb
        .from('organization_memberships')
        .select('organization_id, role')
        .eq('user_id', user.id)
        .eq('status', 'active')
        .limit(1);
    if (memberships.isEmpty) return null;
    final orgId = memberships.first['organization_id'].toString();
    final role = memberships.first['role'].toString();

    final workspaces = await sb
        .from('workspaces')
        .select('id, name, sector_key')
        .eq('organization_id', orgId)
        .limit(1);
    if (workspaces.isEmpty) return null;
    return {
      'organization_id': orgId,
      'workspace_id': workspaces.first['id'].toString(),
      'workspace_name': workspaces.first['name'].toString(),
      'sector_key': workspaces.first['sector_key'].toString(),
      'role': role,
    };
  }

  // --- AGENTS ---
  Future<List<AgentProfile>> fetchAgents() async {
    final rows = await sb.from('agents').select().order('name');
    return rows.map<AgentProfile>((r) => AgentProfile.fromJson(r)).toList();
  }

  Future<void> triggerAgentExecution({
    required String organizationId,
    required String workspaceId,
    required String agentId,
    required String summary,
    Map<String, dynamic> inputPayload = const {},
  }) async {
    final user = currentUser;
    await sb.from('agent_executions').insert({
      'organization_id': organizationId,
      'workspace_id': workspaceId,
      'agent_id': agentId,
      'status': 'queued',
      'summary': summary,
      'input_payload': inputPayload,
      'output_payload': {
        'verified': false,
        'note': 'Queued — awaiting backend agent worker execution.',
        'queued_at': DateTime.now().toUtc().toIso8601String(),
      },
      'created_by': user?.id,
    });
  }

  Stream<List<Map<String, dynamic>>> streamAgentExecutions(String orgId) {
    return sb
        .from('agent_executions')
        .stream(primaryKey: ['id'])
        .eq('organization_id', orgId)
        .order('created_at', ascending: false)
        .limit(20);
  }

  // --- LEADS ---
  Future<List<LeadRecord>> fetchLeads(String orgId) async {
    final rows = await sb
        .from('leads')
        .select()
        .eq('organization_id', orgId)
        .order('created_at', ascending: false);
    return rows.map<LeadRecord>((r) => LeadRecord.fromJson(r)).toList();
  }

  Stream<List<Map<String, dynamic>>> streamLeads(String orgId) {
    return sb
        .from('leads')
        .stream(primaryKey: ['id'])
        .eq('organization_id', orgId)
        .order('created_at', ascending: false);
  }

  Future<void> createLead({
    required String organizationId,
    required String workspaceId,
    required String name,
    required String phone,
    required String email,
    required String company,
    required double estimatedValue,
    String stage = 'WhatsApp Inquiry',
    int bantScore = 72,
    String notes = '',
  }) async {
    await sb.from('leads').insert({
      'organization_id': organizationId,
      'workspace_id': workspaceId,
      'name': name.trim(),
      'phone': phone.trim(),
      'email': email.trim(),
      'company': company.trim(),
      'stage': stage,
      'estimated_value': estimatedValue,
      'bant_score': bantScore,
      'notes': notes.trim(),
    });
  }

  Future<void> updateLeadStage(String leadId, String nextStage) async {
    await sb.from('leads').update({'stage': nextStage}).eq('id', leadId);
  }

  Future<void> updateLeadNotes(String leadId, String notes) async {
    await sb.from('leads').update({'notes': notes}).eq('id', leadId);
  }

  // --- OPPORTUNITIES (HITL APPROVAL) ---
  Future<List<Map<String, dynamic>>> fetchOpportunities(String orgId) async {
    return await sb
        .from('opportunities')
        .select()
        .eq('organization_id', orgId)
        .order('created_at', ascending: false);
  }

  Future<void> createOpportunity({
    required String organizationId,
    required String workspaceId,
    required String title,
    required double valueAmount,
  }) async {
    await sb.from('opportunities').insert({
      'organization_id': organizationId,
      'workspace_id': workspaceId,
      'title': title.trim(),
      'value_amount': valueAmount,
      'approval_status': 'PENDING_APPROVAL',
    });
  }

  Future<void> approveOpportunity(String oppId) async {
    await sb
        .from('opportunities')
        .update({'approval_status': 'APPROVED'})
        .eq('id', oppId);
  }

  // --- WORKFLOWS ---
  Future<List<Map<String, dynamic>>> fetchWorkflows(String orgId) async {
    return await sb
        .from('workflows')
        .select()
        .eq('organization_id', orgId)
        .order('created_at', ascending: false);
  }

  Future<void> createWorkflow({
    required String organizationId,
    required String workspaceId,
    required String name,
    required String description,
  }) async {
    await sb.from('workflows').insert({
      'organization_id': organizationId,
      'workspace_id': workspaceId,
      'name': name.trim(),
      'description': description.trim(),
      'graph_json': {
        'nodes': ['Trigger', 'Teri Qualify', 'Aegis Check', 'Human Approval'],
      },
    });
  }

  // --- PUBLIC DEMO LEADS ---
  Future<void> submitDemoLead({
    required String name,
    required String company,
    required String role,
    required String packageChoice,
    required String workflowNote,
  }) async {
    await sb.from('demo_leads').insert({
      'name': name.trim(),
      'company': company.trim(),
      'role': role.trim(),
      'package_choice': packageChoice,
      'workflow_note': workflowNote.trim(),
      'consent_at': DateTime.now().toUtc().toIso8601String(),
    });
  }

  // --- STORAGE ---
  Future<String> uploadWorkspaceFile({
    required String orgId,
    required String filename,
    required Uint8List bytes,
  }) async {
    final safeName = filename.replaceAll(RegExp(r'[^a-zA-Z0-9._-]'), '_');
    final path = '$orgId/${DateTime.now().millisecondsSinceEpoch}_$safeName';
    await sb.storage.from('profibuis-uploads').uploadBinary(path, bytes);
    return path;
  }

  // --- FASTAPI AI BRIDGE (PRESERVING EXISTING INTELLIGENCE) ---
  Future<BlueprintResult> previewBlueprint(String domain) async {
    final uri = Uri.parse('${AppConfig.apiBaseUrl}/api/v1/public/blueprint-preview');
    final res = await http.post(
      uri,
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'business_input': domain, 'apply_to_workspace': false}),
    );
    if (res.statusCode == 200) {
      return BlueprintResult.fromJson(jsonDecode(res.body) as Map<String, dynamic>);
    }
    throw Exception('Blueprint preview unavailable (${res.statusCode})');
  }

  String customDomainImageUrl(String domain) {
    final q = Uri.encodeQueryComponent(domain.trim().isEmpty ? 'Modern Business' : domain.trim());
    return '${AppConfig.apiBaseUrl}/api/v1/sector-morph/custom-image?business=$q';
  }

  Future<List<Map<String, dynamic>>> fetchPricing(String currency) async {
    final uri = Uri.parse('${AppConfig.apiBaseUrl}/api/v1/billing/pricing?currency=$currency');
    final res = await http.get(uri);
    if (res.statusCode == 200) {
      final data = jsonDecode(res.body) as Map<String, dynamic>;
      return (data['tiers'] as List<dynamic>? ?? [])
          .map((e) => Map<String, dynamic>.from(e as Map))
          .toList();
    }
    throw Exception('Pricing fetch failed');
  }
}
