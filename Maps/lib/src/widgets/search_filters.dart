import 'package:flutter/material.dart';
import '../models/offline_place.dart';

class SearchFilters extends StatelessWidget {
  const SearchFilters({
    super.key,
    required this.country,
    required this.category,
    required this.onChanged,
  });
  final String? country, category;
  final ValueChanged<String> onChanged;
  @override
  Widget build(BuildContext context) => PopupMenuButton<String>(
    tooltip: 'Filter search by country or type',
    onSelected: onChanged,
    icon: Icon(
      Icons.tune,
      color: country != null || category != null
          ? Theme.of(context).colorScheme.primary
          : null,
    ),
    itemBuilder: (_) => [
      const PopupMenuItem(value: 'clear', child: Text('Clear search filters')),
      const PopupMenuItem(enabled: false, child: Text('Country')),
      for (final c in countryNames.entries)
        CheckedPopupMenuItem(
          value: 'country:${c.key}',
          checked: country == c.key,
          child: Text(c.value),
        ),
      const PopupMenuItem(enabled: false, child: Text('Place type')),
      for (final c in [
        'Settlement',
        'Region',
        'Airport',
        'Beach',
        'Island',
        'Mountain',
        'Water',
        'Park',
        'Museum',
        'Temple',
        'Hospital',
        'Campsite',
        'Market',
        'Railway station',
      ])
        CheckedPopupMenuItem(
          value: 'category:$c',
          checked: category == c,
          child: Text(c),
        ),
    ],
  );
}
