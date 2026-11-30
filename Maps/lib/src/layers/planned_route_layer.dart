import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import '../services/route_planner.dart';

class PlannedRouteLayer extends StatelessWidget {
  const PlannedRouteLayer({super.key, required this.planner});
  final RoutePlanner planner;
  @override
  Widget build(BuildContext context) => Stack(
    children: [
      if (planner.result != null)
        PolylineLayer(
          polylines: [
            Polyline(
              points: planner.result!.points,
              strokeWidth: 8,
              color: Theme.of(context).colorScheme.surface,
            ),
            Polyline(
              points: planner.result!.points,
              strokeWidth: 4,
              color: const Color(0xff41694d),
            ),
          ],
        ),
      MarkerLayer(
        markers: [
          for (final entry in [
            (planner.from, Icons.trip_origin, 'From'),
            (planner.to, Icons.flag_outlined, 'To'),
          ])
            if (entry.$1 != null)
              Marker(
                point: entry.$1!.point,
                width: 36,
                height: 36,
                child: Tooltip(
                  message: '${entry.$3}: ${entry.$1!.name}',
                  child: Material(
                    color: Theme.of(context).colorScheme.surface,
                    shape: const CircleBorder(),
                    elevation: 2,
                    child: Icon(
                      entry.$2,
                      size: 22,
                      color: const Color(0xff41694d),
                    ),
                  ),
                ),
              ),
        ],
      ),
    ],
  );
}
