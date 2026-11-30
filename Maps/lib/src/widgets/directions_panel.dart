import 'package:flutter/material.dart';
import '../services/offline_map_data.dart';
import '../services/route_planner.dart';
import '../models/walking_route.dart';
import 'route_endpoint_fields.dart';
import 'route_summary.dart';

class DirectionsPanel extends StatelessWidget {
  const DirectionsPanel({super.key, required this.planner, required this.data});
  final RoutePlanner planner;
  final OfflineMapData data;
  @override
  Widget build(BuildContext context) => Material(
    elevation: 3,
    borderRadius: BorderRadius.circular(22),
    child: Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        ListTile(
          subtitle: Text(
            '${planner.isDriving ? 'Drive' : 'Walk'} · Intramuros pilot',
          ),
          title: Text(
            'Directions',
            style: Theme.of(context).textTheme.titleLarge,
          ),
          trailing: IconButton(
            tooltip: 'Close directions',
            onPressed: planner.close,
            icon: const Icon(Icons.close),
          ),
        ),
        Flexible(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              mainAxisSize: MainAxisSize.min,
              children: [
                SegmentedButton<TravelMode>(
                  segments: const [
                    ButtonSegment(
                      value: TravelMode.walk,
                      icon: Icon(Icons.directions_walk),
                      label: Text('Walk'),
                    ),
                    ButtonSegment(
                      value: TravelMode.drive,
                      icon: Icon(Icons.directions_car_outlined),
                      label: Text('Drive'),
                    ),
                  ],
                  selected: {planner.mode},
                  onSelectionChanged: (values) =>
                      planner.setMode(values.single),
                ),
                const SizedBox(height: 8),
                Text(
                  planner.isDriving
                      ? 'Car routing · Intramuros only. Full-country driving packs are not installed. Motorcycle routing is not included.'
                      : 'Walking pilot · Intramuros, Manila. Stay within the downloaded pilot area.',
                ),
                RouteEndpointFields(planner: planner, data: data),
                FilledButton.icon(
                  onPressed:
                      planner.busy || planner.from == null || planner.to == null
                      ? null
                      : planner.calculate,
                  icon: Icon(
                    planner.isDriving
                        ? Icons.directions_car_outlined
                        : Icons.directions_walk,
                  ),
                  label: Text(
                    planner.busy
                        ? 'Calculating locally…'
                        : 'Calculate ${planner.isDriving ? 'driving' : 'walking'} route',
                  ),
                ),
                Wrap(
                  spacing: 8,
                  children: [
                    TextButton(
                      onPressed: planner.showCoverage,
                      child: const Text('Show pilot area'),
                    ),
                    TextButton(
                      onPressed: planner.busy ? null : planner.sample,
                      child: Text(
                        planner.isDriving
                            ? 'Try sample drive'
                            : 'Try sample walk',
                      ),
                    ),
                  ],
                ),
                if (planner.busy) const LinearProgressIndicator(),
                if (planner.error != null)
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 8),
                    child: Text(
                      planner.error!,
                      style: TextStyle(
                        color: Theme.of(context).colorScheme.error,
                      ),
                    ),
                  ),
                if (planner.result != null)
                  RouteSummary(route: planner.result!),
              ],
            ),
          ),
        ),
      ],
    ),
  );
}
