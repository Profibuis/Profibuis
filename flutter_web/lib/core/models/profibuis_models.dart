import 'package:flutter/material.dart';

class AgentProfile {
  final String id;
  final String name;
  final String displayName;
  final String roleTitle;
  final String description;
  final String avatarKey;
  final bool isActive;

  const AgentProfile({
    required this.id,
    required this.name,
    required this.displayName,
    required this.roleTitle,
    required this.description,
    required this.avatarKey,
    required this.isActive,
  });

  factory AgentProfile.fromJson(Map<String, dynamic> json) {
    return AgentProfile(
      id: json['id']?.toString() ?? '',
      name: json['name']?.toString() ?? '',
      displayName: json['display_name']?.toString() ?? '',
      roleTitle: json['role_title']?.toString() ?? '',
      description: json['description']?.toString() ?? '',
      avatarKey: json['avatar_key']?.toString() ?? 'morph',
      isActive: json['is_active'] == true,
    );
  }

  Color get accentColor {
    switch (avatarKey) {
      case 'morph':
        return const Color(0xFF7C3AED);
      case 'pulse':
        return const Color(0xFF10B981);
      case 'concierge':
        return const Color(0xFF22D3EE);
      case 'command':
        return const Color(0xFF3B82F6);
      case 'retain':
        return const Color(0xFFF97316);
      case 'sandbox':
        return const Color(0xFF6366F1);
      case 'studio':
        return const Color(0xFFD946EF);
      case 'scout':
        return const Color(0xFF0D9488);
      case 'bridge':
        return const Color(0xFF0284C7);
      case 'ledger':
        return const Color(0xFF2563EB);
      case 'aegis':
        return const Color(0xFFE11D48);
      case 'analyst':
        return const Color(0xFF0EA5E9);
      default:
        return const Color(0xFF7C3AED);
    }
  }
}

class BlueprintResult {
  final String sectorKey;
  final String sectorLabel;
  final List<String> stages;
  final List<String> fields;
  final String botName;
  final String botGreeting;

  const BlueprintResult({
    required this.sectorKey,
    required this.sectorLabel,
    required this.stages,
    required this.fields,
    required this.botName,
    required this.botGreeting,
  });

  factory BlueprintResult.fromJson(Map<String, dynamic> json) {
    final bot = (json['client_bot'] as Map<String, dynamic>?) ?? {};
    return BlueprintResult(
      sectorKey: json['sector_key']?.toString() ?? 'custom',
      sectorLabel: json['sector_label']?.toString() ?? 'Modern Business',
      stages: (json['stages'] as List<dynamic>? ?? []).map((e) => e.toString()).toList(),
      fields: (json['fields'] as List<dynamic>? ?? []).map((e) => e.toString()).toList(),
      botName: bot['bot_name']?.toString() ?? 'Profibuis Concierge™',
      botGreeting: bot['bot_greeting']?.toString() ??
          'Welcome! Tell me what you need and I will qualify and schedule your next step.',
    );
  }
}

class LeadRecord {
  final String id;
  final String organizationId;
  final String workspaceId;
  final String name;
  final String phone;
  final String email;
  final String company;
  final String stage;
  final double estimatedValue;
  final String currency;
  final int bantScore;
  final String notes;
  final DateTime createdAt;

  const LeadRecord({
    required this.id,
    required this.organizationId,
    required this.workspaceId,
    required this.name,
    required this.phone,
    required this.email,
    required this.company,
    required this.stage,
    required this.estimatedValue,
    required this.currency,
    required this.bantScore,
    required this.notes,
    required this.createdAt,
  });

  factory LeadRecord.fromJson(Map<String, dynamic> json) {
    return LeadRecord(
      id: json['id']?.toString() ?? '',
      organizationId: json['organization_id']?.toString() ?? '',
      workspaceId: json['workspace_id']?.toString() ?? '',
      name: json['name']?.toString() ?? '',
      phone: json['phone']?.toString() ?? '',
      email: json['email']?.toString() ?? '',
      company: json['company']?.toString() ?? '',
      stage: json['stage']?.toString() ?? 'WhatsApp Inquiry',
      estimatedValue: (json['estimated_value'] as num?)?.toDouble() ?? 0,
      currency: json['currency']?.toString() ?? 'INR',
      bantScore: (json['bant_score'] as num?)?.toInt() ?? 50,
      notes: json['notes']?.toString() ?? '',
      createdAt: DateTime.tryParse(json['created_at']?.toString() ?? '') ?? DateTime.now(),
    );
  }
}
