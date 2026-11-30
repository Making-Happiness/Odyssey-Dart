import 'package:flutter/material.dart';
import '../models/walking_route.dart';

class RouteSummary extends StatelessWidget {
  const RouteSummary({super.key, required this.route});
  final WalkingRoute route;
  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      const Divider(),
      Text(
        '${(route.seconds / 60).ceil()} min · ${(route.metres / 1000).toStringAsFixed(2)} km',
        style: Theme.of(context).textTheme.titleLarge,
      ),
      Text(
        'Estimated arrival ${TimeOfDay.fromDateTime(DateTime.now().add(Duration(seconds: route.seconds.ceil()))).format(context)} if leaving now',
      ),
      const SizedBox(height: 8),
      Text(
        route.mode == TravelMode.drive
            ? 'Fastest estimated car route in this snapshot. Time excludes traffic, signals, parking and unmapped endpoint approaches. No live navigation.'
            : 'Shortest mapped walking route. Approximate walking time; no live conditions, elevation or turn-by-turn guidance.',
      ),
      Text(
        'Endpoint offsets: ${route.startOffset.round()} m / ${route.endOffset.round()} m. Distance excludes these unmapped approaches.',
      ),
      ExpansionTile(
        title: Text(
          route.mode == TravelMode.drive
              ? 'Driving segments'
              : 'Walking segments',
        ),
        tilePadding: EdgeInsets.zero,
        children: [
          for (final step in route.segments)
            ListTile(
              dense: true,
              contentPadding: EdgeInsets.zero,
              leading: Icon(
                route.mode == TravelMode.drive
                    ? Icons.directions_car_outlined
                    : Icons.directions_walk,
              ),
              title: Text(step.$1),
              trailing: Text('${step.$2.round()} m'),
            ),
        ],
      ),
    ],
  );
}
