"""Batch-era map, train ride, and Evergreen City terminal screens."""
from Scripts.console_input import key
import random
import re

MAP_FOREST = ('%xlorange%                            ⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀',
 '%xlorange%                            ⠀⠀⠀⠀⠀⢠⠄⠀⡐⠀⠀⠀⠀⠀⠀⠀⠀⠀⠄⠀⠳⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀',
 '%xlorange%                            ⠀⠀⠀⠀⠀⡈⣀⡴⢧⣀⠀⠀⣀⣠⠤⠤⠤⠤⣄⣀⠀⠀⠈⠀⠀⠀⠀',
 '%xlorange%                            ⠀⠀⠀⠀⠀⠀⠀⠘⠏⢀⡴⠊⠁⠀⠄⠀⠀⠀⠀⠈⠙⠢⡀⠀⠀⠀⠀⠀⠀⠀⠀   ',
 '%xlorange%                            ⠀⠀⠀⠀⠀⠀⠀⠀⣰⠋⠀⠀⠀⠈⠁⠀⠀⠀⠀⠀⠀⠀⠘⢶⣶⣒⡶⠦⣠⣀⠀   %xlyellow%██      ██    ████    '
 '██████  ',
 '%xlorange%                            ⠀⠀⠀⠀⠀⠀⢀⣰⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠂⠀⠀⠈⣟⠲⡎⠙⢦⠈⢧   %xlyellow%████  ████  ██    ██  '
 '██    ██',
 '%xlorange%                            ⠀⠀⠀⣠⢴⡾⢟⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣸⡰⢃⡠⠋⣠⠋   %xlyellow%██  ██  ██  ████████  '
 '██████  ',
 '%xlorange%                            ⠐⠀⠞⣱⠋⢰⠁⢿⠀⠀⠀⠀⠄⢂⠀⠀⠀⠀⠀⣀⣠⠠⢖⣋⡥⢖⣩⠔⠊⠀⠀   %xlyellow%██      ██  ██    ██  '
 '██      ',
 '%xlorange%                            ⠈⠠⡀⠹⢤⣈⣙⠚⠶⠤⠤⠤⠴⠶⣒⣒⣚⣨⠭⢵⣒⣩⠬⢖⠏⠁⢀⣀⠀⠀⠀   %xlyellow%██      ██  ██    ██  '
 '██      ',
 '%xlorange%                            ⠀⠀⠈⠓⠒⠦⠍⠭⠭⣭⠭⠭⠭⠭⡿⡓⠒⠛⠉⠉⠀⠀⣠⠇⠀⠀⠘⠞⠀',
 '%xlorange%                            ⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠓⢤⣀⠀⠁⠀⠀⠀⠀⣀⡤⠞⠁⠀⣰⣆⠀⠀⠀',
 '%xlorange%                            ⠀⠀⠀⠀⠀⠀⠿⠀⠀⠀⠀⠀⠉⠉⠙⠒⠒⠚⠉⠁⠀⠀⠀⠁⢣⡎⠁⠀⠀',
 '%xlorange%                            ⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠂⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀')
MAP_CARDS = (('                                    %x2%╭┤ %xa%Selected %x2%├───────────╮  '
  '%x8%╭────────────────────────╮                     ',
  '                                    %x2%│                       │  %x8%│                        '
  '│                     ',
  '                                    %x2%│        %xa%%bold%Newfair        %unbold%%x2%│  %x8%│     '
  '%x7%Evergreen City     %x8%│                     ',
  '                                    %x2%│                       │  %x8%│                        '
  '│                     ',
  '                                    %x2%╰───────────────────────╯  '
  '%x8%╰────────────────────────╯                     '),
 ('                                    %x8%╭───────────────────────╮  %x2%╭┤ %xa%Selected '
  '%x2%├────────────╮                     ',
  '                                    %x8%│                       │  %x2%│                        '
  '│                     ',
  '                                    %x8%│        %x7%Newfair        %x8%│  %x2%│     %xa%%bold%Evergreen '
  'City     %unbold%%x2%│                     ',
  '                                    %x8%│                       │  %x2%│                        '
  '│                     ',
  '                                    %x8%╰───────────────────────╯  '
  '%x2%╰────────────────────────╯                     '))
MAP_PANEL = ('                  %rgb%255;204;203m%x0% '
 '█████████████████████████████████████████████████████████████████████████████████████████  ',
 '                '
 '%x0%████%rgb%2;46;31m███████████████████████████████████████%rgb%255;204;203m%x0%██████%xc%%rgb%49;19;20m████████████████████████████████████████%rgb%255;204;203m%x0%████',
 '                '
 '%x0%██%rgb%2;46;31m███████████████████████████████████████████%rgb%255;204;203m%x0%██%xc%%rgb%49;19;20m████████████████████████████████████████████%rgb%255;204;203m%x0%██',
 '                '
 '%x0%██%rgb%2;46;31m███████████████████████████████████████████%rgb%255;204;203m%x0%██%xc%%rgb%49;19;20m████████████████████████████████████████████%rgb%255;204;203m%x0%██',
 '                '
 '%x0%██%rgb%2;46;31m███████████████████████████████████████████%rgb%255;204;203m%x0%██%xc%%rgb%49;19;20m████████████████████████████████████████████%rgb%255;204;203m%x0%██',
 '                '
 '%x0%██%rgb%2;46;31m███████████████████████████████████████████%rgb%255;204;203m%x0%██%xc%%rgb%49;19;20m████████████████████████████████████████████%rgb%255;204;203m%x0%██',
 '                '
 '%x0%████%rgb%2;46;31m███████████████████████████████████████%rgb%255;204;203m%x0%██████%xc%%rgb%49;19;20m████████████████████████████████████████%rgb%255;204;203m%x0%████',
 '                %x0%  '
 '█████████████████████████████████████████████████████████████████████████████████████████')
MAP_CURRENT_RED = ('%xlred%                            ⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀',
 '%xlred%                            ⠀⠀⠀⠀⠀⢠⠄⠀⡐⠀⠀⠀⠀⠀⠀⠀⠀⠀⠄⠀⠳⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀',
 '%xlred%                            ⠀⠀⠀⠀⠀⡈⣀⡴⢧⣀⠀⠀⣀⣠⠤⠤⠤⠤⣄⣀⠀⠀⠈⠀⠀⠀⠀',
 '%xlred%                            ⠀⠀⠀⠀⠀⠀⠀⠘⠏⢀⡴⠊⠁⠀⠄⠀⠀⠀⠀⠈⠙⠢⡀⠀⠀⠀⠀⠀⠀⠀⠀   ',
 '%xlred%                            ⠀⠀⠀⠀⠀⠀⠀⠀⣰⠋⠀⠀⠀⠈⠁⠀⠀⠀⠀⠀⠀⠀⠘⢶⣶⣒⡶⠦⣠⣀⠀   %xc%██      ██    ████    ██████  ',
 '%xlred%                            ⠀⠀⠀⠀⠀⠀⢀⣰⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠂⠀⠀⠈⣟⠲⡎⠙⢦⠈⢧   %xc%████  ████  ██    ██  ██    ██',
 '%xlred%                            ⠀⠀⠀⣠⢴⡾⢟⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣸⡰⢃⡠⠋⣠⠋   %xc%██  ██  ██  ████████  ██████  ',
 '%xlred%                            ⠐⠀⠞⣱⠋⢰⠁⢿⠀⠀⠀⠀⠄⢂⠀⠀⠀⠀⠀⣀⣠⠠⢖⣋⡥⢖⣩⠔⠊⠀⠀   %xc%██      ██  ██    ██  ██      ',
 '%xlred%                            ⠈⠠⡀⠹⢤⣈⣙⠚⠶⠤⠤⠤⠴⠶⣒⣒⣚⣨⠭⢵⣒⣩⠬⢖⠏⠁⢀⣀⠀⠀⠀   %xc%██      ██  ██    ██  ██      ',
 '%xlred%                            ⠀⠀⠈⠓⠒⠦⠍⠭⠭⣭⠭⠭⠭⠭⡿⡓⠒⠛⠉⠉⠀⠀⣠⠇⠀⠀⠘⠞⠀⠀⠀\x1b[0J',
 '%xlred%                            ⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠓⢤⣀⠀⠁⠀⠀⠀⠀⣀⡤⠞⠁⠀⣰⣆⠀⠀⠀⠀⠀\x1b[0J',
 '%xlred%                            ⠀⠀⠀⠀⠀⠀⠿⠀⠀⠀⠀⠀⠉⠉⠙⠒⠒⠚⠉⠁⠀⠀⠀⠁⢣⡎⠁⠀⠀⠀⠀\x1b[0J',
 '%xlred%                            ⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠂⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀\x1b[0J')
MAP_CURRENT_GREEN = ('%xa%                            ⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀',
 '%xa%                            ⠀⠀⠀⠀⠀⢠⠄⠀⡐⠀⠀⠀⠀⠀⠀⠀⠀⠀⠄⠀⠳⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀',
 '%xa%                            ⠀⠀⠀⠀⠀⡈⣀⡴⢧⣀⠀⠀⣀⣠⠤⠤⠤⠤⣄⣀⠀⠀⠈⠀⠀⠀⠀',
 '%xa%                            ⠀⠀⠀⠀⠀⠀⠀⠘⠏⢀⡴⠊⠁⠀⠄⠀⠀⠀⠀⠈⠙⠢⡀⠀⠀⠀⠀⠀⠀⠀⠀   ',
 '%xa%                            ⠀⠀⠀⠀⠀⠀⠀⠀⣰⠋⠀⠀⠀⠈⠁⠀⠀⠀⠀⠀⠀⠀⠘⢶⣶⣒⡶⠦⣠⣀⠀   %x2%██      ██    ████    ██████  ',
 '%xa%                            ⠀⠀⠀⠀⠀⠀⢀⣰⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠂⠀⠀⠈⣟⠲⡎⠙⢦⠈⢧   %x2%████  ████  ██    ██  ██    ██',
 '%xa%                            ⠀⠀⠀⣠⢴⡾⢟⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣸⡰⢃⡠⠋⣠⠋   %x2%██  ██  ██  ████████  ██████  ',
 '%xa%                            ⠐⠀⠞⣱⠋⢰⠁⢿⠀⠀⠀⠀⠄⢂⠀⠀⠀⠀⠀⣀⣠⠠⢖⣋⡥⢖⣩⠔⠊⠀⠀   %x2%██      ██  ██    ██  ██      ',
 '%xa%                            ⠈⠠⡀⠹⢤⣈⣙⠚⠶⠤⠤⠤⠴⠶⣒⣒⣚⣨⠭⢵⣒⣩⠬⢖⠏⠁⢀⣀⠀⠀⠀   %x2%██      ██  ██    ██  ██      ',
 '%xa%                            ⠀⠀⠈⠓⠒⠦⠍⠭⠭⣭⠭⠭⠭⠭⡿⡓⠒⠛⠉⠉⠀⠀⣠⠇⠀⠀⠘⠞⠀⠀⠀\x1b[0J',
 '%xa%                            ⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠓⢤⣀⠀⠁⠀⠀⠀⠀⣀⡤⠞⠁⠀⣰⣆⠀⠀⠀⠀⠀\x1b[0J',
 '%xa%                            ⠀⠀⠀⠀⠀⠀⠿⠀⠀⠀⠀⠀⠉⠉⠙⠒⠒⠚⠉⠁⠀⠀⠀⠁⢣⡎⠁⠀⠀⠀⠀\x1b[0J',
 '%xa%                            ⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠂⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀\x1b[0J')
MAP_CURRENT_CARD = ('                              %x7%╭────┤ %xlyellow%Currently in:%x7% ├────╮',
 '                              %x7%│                         │',
 '                              %x7%│         %xe%%bold%Newfair%reset%%X7%         │    '
 '%x6%%bold%›%xlyellow%›%xe%›%reset%',
 '                              %x7%│                         │',
 '                              %x7%╰─────────────────────────╯%reset%')
MAP_NEWFAIR_DESTINATION = ((20, 69, '%x7%╭─────┤ %xlred%Destination:%x7% ├─────╮'),
 (21, 69, '%x7%│                          │'),
 (22, 69, '%x7%│          %xc%%bold%Newfair%reset%%X7%         │'),
 (23, 69, '%x7%│                          │'),
 (24, 69, '%x7%╰──────────────────────────╯%reset%'))
MAP_CITY_DESTINATION = ((20, 69, '%x7%╭─────┤ %x2%Destination:%x7% ├─────╮'),
 (21, 69, '%x7%│                          │'),
 (22, 69, '%x7%│      %xa%%bold%Evergreen City%reset%%X7%      │'),
 (23, 69, '%x7%│                          │'),
 (24, 69, '%x7%╰──────────────────────────╯%reset%'))
MAP_NEWFAIR_PANEL = ('                  %rgb%255;204;203m%x0% '
 '█████████████████████████████████████████████████████████████████████████████████████████  ',
 '                '
 '%x0%████%rgb%2;46;31m%x0%%xb0%███████████████████████████████████████%rgb%255;204;203m%x0%██████%xc%%RGB%83;67;5m████████████████████████████████████████%rgb%255;204;203m%x0%████',
 '                '
 '%x0%██%rgb%2;46;31m%x0%%xb0%███████████████████████████████████████████%rgb%255;204;203m%x0%██%xc%%RGB%83;67;5m████████████████████████████████████████████%rgb%255;204;203m%x0%██',
 '                '
 '%x0%██%rgb%2;46;31m%x0%%xb0%███████████████████████████████████████████%rgb%255;204;203m%x0%██%xc%%RGB%83;67;5m████████████████████████████████████████████%rgb%255;204;203m%x0%██',
 '                '
 '%x0%██%rgb%2;46;31m%x0%%xb0%███████████████████████████████████████████%rgb%255;204;203m%x0%██%xc%%RGB%83;67;5m████████████████████████████████████████████%rgb%255;204;203m%x0%██',
 '                '
 '%x0%██%rgb%2;46;31m%x0%%xb0%███████████████████████████████████████████%rgb%255;204;203m%x0%██%xc%%RGB%83;67;5m████████████████████████████████████████████%rgb%255;204;203m%x0%██',
 '                '
 '%x0%████%rgb%2;46;31m%x0%%xb0%███████████████████████████████████████%rgb%255;204;203m%x0%██████%xc%%RGB%83;67;5m████████████████████████████████████████%rgb%255;204;203m%x0%████',
 '                %x0%  '
 '█████████████████████████████████████████████████████████████████████████████████████████')
MAP_CITY_PANEL = ('                  %rgb%255;204;203m%x0% '
 '█████████████████████████████████████████████████████████████████████████████████████████  ',
 '                '
 '%x0%████%rgb%2;46;31m███████████████████████████████████████%rgb%255;204;203m%x0%██████%xc%%RGB%83;67;5m████████████████████████████████████████%rgb%255;204;203m%x0%████',
 '                '
 '%x0%██%rgb%2;46;31m███████████████████████████████████████████%rgb%255;204;203m%x0%██%xc%%RGB%83;67;5m████████████████████████████████████████████%rgb%255;204;203m%x0%██',
 '                '
 '%x0%██%rgb%2;46;31m███████████████████████████████████████████%rgb%255;204;203m%x0%██%xc%%RGB%83;67;5m████████████████████████████████████████████%rgb%255;204;203m%x0%██',
 '                '
 '%x0%██%rgb%2;46;31m███████████████████████████████████████████%rgb%255;204;203m%x0%██%xc%%RGB%83;67;5m████████████████████████████████████████████%rgb%255;204;203m%x0%██',
 '                '
 '%x0%██%rgb%2;46;31m███████████████████████████████████████████%rgb%255;204;203m%x0%██%xc%%RGB%83;67;5m████████████████████████████████████████████%rgb%255;204;203m%x0%██',
 '                '
 '%x0%████%rgb%2;46;31m███████████████████████████████████████%rgb%255;204;203m%x0%██████%xc%%RGB%83;67;5m████████████████████████████████████████%rgb%255;204;203m%x0%████',
 '                %x0%  '
 '█████████████████████████████████████████████████████████████████████████████████████████')
MAP_NEWFAIR_ACTIONS = ((29, 29, '%xa%%RGBack%2;46;31m%bold%%x0%%xb0%%reset%'),
 (30, 32, '%xa%%RGBack%2;46;31m%italic%%x0%%xb0%%reset%'),
 (29, 71, "%xlyellow%%RGBack%83;67;5m%bold%I'd rather go somewhere else! %reset%"),
 (30, 79, '%xlyellow%%RGBack%83;67;5m%italic% › press %b_return% ‹%xf%%unbold%'))
MAP_CITY_ACTIONS = ((29, 29, "%xa%%RGBack%2;46;31m%bold%Travel time - let's go! %reset%"),
 (30, 32, '%xa%%RGBack%2;46;31m%italic% › press %d_return% ‹%reset%'),
 (29, 71, "%xlyellow%%RGBack%83;67;5m%bold%I'd rather go somewhere else! %reset%"),
 (30, 79, '%xlyellow%%RGBack%83;67;5m%italic% › press %b_return% ‹%xf%%unbold%'))
CITY_ART = ((10,
  1,
  '                                                           '
  '%x7%.                                                              '),
 (11,
  1,
  '                                %rgb%208;255;188m  . .  %xf%                  %x7% -:-   %xb%          .  '
  '.  .                                         '),
 (12,
  1,
  "                                %rgb%208;255;188m.'.:,'.%xf%      %xe%  .  .  .    %x7% ' .   %xb%        "
  '. \\ │ / .                                        '),
 (13,
  1,
  "                                %rgb%208;255;188m.'.;.`.%xf%      %xe% ._. ! ._.     %x7%  \\  "
  '%xb%        .__\\:/__.                                        '),
 (14,
  1,
  "                                %rgb%208;255;188m `,:.'%xf%       %xe%  ._\\!/_.                %xb%     "
  ".';`.      . ' .                               "),
 (15,
  1,
  "                                %rgb%208;255;188m ,'   %xf%       %xe%   . ! .      %x7%  ,.,      "
  '%x3%..======..     %xb%  .:.                                '),
 (16,
  1,
  '                                %rgb%208;255;188m,     %xf%       %xe%     .        %x7% ._!_.     '
  "%x3%││::: : │ .    %xb%    ',                               "),
 (17,
  1,
  '                    %xa%     .====.,      %xlyellow%            %xe%.         %xf% %x7% ;  %x3%.~.===: : '
  ': :│   ..===.  %xb%                                '),
 (18,
  1,
  '                    %xa%     │.::\'││      %xlyellow%.=====.,    ..=======.~,%xf%   %x3%│"│: :│::::::│   '
  '││:::│=====│                            '),
 (19,
  1,
  '                    %xa% ____│ :::│!__.,  %xlyellow%│:::::│!_,   │: :: ::│"│%xf%l_l%x3%│"│:: '
  '│:;;:::│___!│ ::│: : :│                            '),
 (20,
  1,
  '                    %xa%│:: :│::: │:: │!__%xlyellow%│; :: │: │===::: :: :│"│%xf%│_│%x3%│"│ : │: :: :│: : '
  '│:: │:::::│                            '),
 (21,
  1,
  '                    %xa%│::::│ _::│: '
  ':│:::%xlyellow%│:===:│::│:::│:===F=:│"!%xf%/│\\%x3%!"│::F│:====:│::_:│: '
  ':│::__:│                            '),
 (22,
  1,
  '                    '
  '%xa%!__[]![_]_!_[]![]_%xlyellow%!_[__]![]![_]![_][I_]!%xf%//_:_\\\\%x3%![]I![_][_]!_[_]![]_!_[__]!                            '),
 (23,
  1,
  '%x8%---------------------------------------------------------%x7%+-----------+%x8%--------------------------------------------------------'),
 (24,
  1,
  '%x8% %x1%~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ %x8%  │%xf%=    :    =%x8%│ %x1%~ ~ ~ ~ ~ '
  '~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~'),
 (25,
  1,
  '%x8% %x1% ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~%x8%  │%xf%=    :    =%x8%│%x1%  ~ ~ ~ ~ ~ '
  '~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~                                                     '),
 (26,
  1,
  '%x8%---------------------------------------------------------%x7%+-----------+%x8%--------------------------------------------------------'),
 (27, 1, '%x7%─────────────────────────────────────────────────────────╯     %xf%:%x7%     │'),
 (28,
  1,
  '%x7%    %xlred%%bold%    ____      %reset%%xf%                                             %xf%:%x7%     '
  '│'),
 (29,
  1,
  '%x7%    %xlred%%bold% __/  |_\\_    %reset%%xf%                                            '
  '%xf%/%x7%      │'),
 (30,
  1,
  '%x7%    %xlred%%bold%|  _     _``-.%reset%%xf% %xf%── ── ── ── ── ── ── ── ── ── ── ── ── ── ─ %x7%    '
  '╭─╯'),
 (31,
  1,
  "%x7%    %xlred%%bold%'-(_)---(_)--'%reset%%xf% %x7%                                              ╭─╯"),
 (32, 1, '%x7%                                                               ╭─╯'),
 (33, 1, '%x7%───────────────────────────────────────────────────────────────╯'))
CITY_LABELS = ((20, 5, '%reset%%rgb%%xa%%bold%      %rgb%180;255;189m[1]'),
 (21, 5, '%reset%%rgb%%xa%%rgb%208;255;188mFragment™ Corp.%unbold%%xlorange%'),
 (15, 37, '%reset%%rgb%%xa%%bold%    %xe%[2]'),
 (16, 37, '%reset%%rgb%%xlyellow%Skillie HQ%unbold%%xlorange%'),
 (20, 97, '%reset%%rgb%%xa%%bold%     %rgb%180;255;250m[3]'),
 (21, 97, '%reset%%rgb%%xa%%rgb%160;255;250mBigHardⓇ Tech%unbold%%xlorange%'),
 (29, 78, '%x7%%unbold%%xa%╭──────────────────╮'),
 (30,
  78,
  '%x7%%unbold%%xa%│  '
  '%bold%%rgb%185;255;198mE%rgb%182;255;193mv%rgb%180;255;187me%rgb%177;255;181mr%rgb%176;255;175mg%rgb%174;254;169mr%rgb%173;254;163me%rgb%172;254;156me%rgb%171;253;149mn%rgb%171;253;142m '
  '%rgb%170;252;135mC%rgb%171;251;128mi%rgb%171;251;120mt%rgb%172;250;112my%unbold%%xa%  │'),
 (31,
  78,
  '%x7%%unbold%%xa%│ %xa%Population: '
  '%rgb%99;218;88m6%rgb%117;230;85m5%rgb%135;242;82m0%rgb%154;254;77m0%unbold%%xa% │'),
 (32, 78, '%x7%%unbold%%xa%╰┬────────────────┬╯'))
TRAIN_CAR = ('%reset%%xf%%bold%                                               _________                            ',
 '%reset%%xf%%bold%                                              │=========│                           ',
 '%reset%%xf%%bold%                     __[]__         _          \\_______/                            ',
 '%reset%%xf%%bold% +================+ /______\\     __(_)__    ()  \\_____/   ()                        ',
 '%reset%%xf%%bold%  `-+ +-----+---+ │ │------│    /_______\\  /__\\  │   │ +======+                     ',
 '%reset%%xf%%bold%    │ │     │   │ +-+------+-.  │=======│ [____] │   │ ││    ││                     ',
 '%reset%%xf%%bold%    │ │     │   │ │o          \\_│___  __│__//\\\\__│___│_+======+                     ',
 '%reset%%xf%%bold%    │ +=========+ │o                                     o││=+                      ',
 '%reset%%xf%%bold%    │ *         * │o                                     o││││                      ',
 '%reset%%xf%%bold%    │    --%--    │o~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~o││=+                      ',
 '%reset%%xf%%bold%    +=====================================+-----------+====+                        ',
 '%reset%%xf%%bold%        │==/ ------ \\=====/ ------ \\===---││o        o││____                        ',
 '%reset%%xf%%bold%          // \\  L_/__\\___//_\\__L_/__\\_/ '
 '/=││o~~~~~~~~o││===\\\\_____                  ',
 '%reset%%xf%%bold%         ││__ /.  ___________ .  ______/ +==============+      \\  \\_                ',
 '%reset%%xf%%bold%         ││   \\__/   ││ ││   \\__/   ││     //--\\\\  //--\\\\\\\\   \\ \\ '
 '\\\\\\_              ',
 '%reset%%xf%%bold%          \\\\ / ││ \\ //   \\\\ / ││ \\ //     (( [] ))(( [] '
 '))\\\\_\\_\\_\\_\\\\\\\\             ',
 '%reset%%xf%%bold%           \\========/     \\========/       \\____/  \\____/  `-----------+            ')
TRAIN_TITLE_MODES = (((3,
   ' %rgb%204;177;133m         ██    %rgb%204;177;133m██    %rgb%204;177;133m██        %xlorange%██████████  '
   '%xlorange%██████    %xlorange%  ████    %xlorange%██      ██  %xlorange%████████  %xlorange%██          '
   '%rgb%204;177;133m██    %rgb%204;177;133m██    %rgb%204;177;133m██    '),
  (4,
   ' %rgb%204;177;133m           ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██      %xlorange%    ██      '
   '%xlorange%██    ██  %xlorange%██    ██  %xlorange%██      ██  %xlorange%██        %xlorange%██          '
   '%rgb%204;177;133m  ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██  '),
  (5,
   ' %rgb%204;177;133m             ██%rgb%204;177;133m    ██%rgb%204;177;133m    ██    %xlorange%    ██      '
   '%xlorange%██████    %xlorange%████████  %xlorange% ██    ██   %xlorange%██████    %xlorange%██          '
   '%rgb%204;177;133m    ██%rgb%204;177;133m    ██%rgb%204;177;133m    ██'),
  (6,
   ' %rgb%204;177;133m           ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██      %xlorange%    ██      '
   '%xlorange%██  ██    %xlorange%██    ██  %xlorange%  ██  ██    %xlorange%██        %xlorange%██          '
   '%rgb%204;177;133m  ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██  '),
  (7,
   ' %rgb%204;177;133m         ██    %rgb%204;177;133m██    %rgb%204;177;133m██        %xlorange%    ██      '
   '%xlorange%██    ██  %xlorange%██    ██  %xlorange%    ██      %xlorange%████████  %xlorange%███████     '
   '%rgb%204;177;133m██    %rgb%204;177;133m██    %rgb%204;177;133m██    ')),
 ((3,
   ' %xf%         ██    %rgb%204;177;133m██    %rgb%204;177;133m██        %xlorange%██████████  '
   '%xlorange%██████    %xlorange%  ████    %xlorange%██      ██  %xlorange%████████  %xlorange%██          '
   '%rgb%204;177;133m██    %rgb%204;177;133m██    %rgb%204;177;133m██    '),
  (4,
   ' %xf%           ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██      %xlorange%    ██      '
   '%xlorange%██    ██  %xlorange%██    ██  %xlorange%██      ██  %xlorange%██        %xlorange%██          '
   '%rgb%204;177;133m  ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██  '),
  (5,
   ' %xf%             ██%rgb%204;177;133m    ██%rgb%204;177;133m    ██    %xlorange%    ██      '
   '%xlorange%██████    %xlorange%████████  %xlorange% ██    ██   %xlorange%██████    %xlorange%██          '
   '%rgb%204;177;133m    ██%rgb%204;177;133m    ██%rgb%204;177;133m    ██'),
  (6,
   ' %xf%           ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██      %xlorange%    ██      '
   '%xlorange%██  ██    %xlorange%██    ██  %xlorange%  ██  ██    %xlorange%██        %xlorange%██          '
   '%rgb%204;177;133m  ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██  '),
  (7,
   ' %xf%         ██    %rgb%204;177;133m██    %rgb%204;177;133m██        %xlorange%    ██      '
   '%xlorange%██    ██  %xlorange%██    ██  %xlorange%    ██      %xlorange%████████  %xlorange%███████     '
   '%rgb%204;177;133m██    %rgb%204;177;133m██    %rgb%204;177;133m██    ')),
 ((3,
   ' %rgb%204;177;133m         ██    %xf%██    %rgb%204;177;133m██        %xlorange%██████████  '
   '%xlorange%██████    %xlorange%  ████    %xlorange%██      ██  %xlorange%████████  %xlorange%██          '
   '%rgb%204;177;133m██    %rgb%204;177;133m██    %rgb%204;177;133m██    '),
  (4,
   ' %rgb%204;177;133m           ██  %xf%  ██  %rgb%204;177;133m  ██      %xlorange%    ██      '
   '%xlorange%██    ██  %xlorange%██    ██  %xlorange%██      ██  %xlorange%██        %xlorange%██          '
   '%rgb%204;177;133m  ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██  '),
  (5,
   ' %rgb%204;177;133m             ██%xf%    ██%rgb%204;177;133m    ██    %xlorange%    ██      '
   '%xlorange%██████    %xlorange%████████  %xlorange% ██    ██   %xlorange%██████    %xlorange%██          '
   '%rgb%204;177;133m    ██%rgb%204;177;133m    ██%rgb%204;177;133m    ██'),
  (6,
   ' %rgb%204;177;133m           ██  %xf%  ██  %rgb%204;177;133m  ██      %xlorange%    ██      '
   '%xlorange%██  ██    %xlorange%██    ██  %xlorange%  ██  ██    %xlorange%██        %xlorange%██          '
   '%rgb%204;177;133m  ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██  '),
  (7,
   ' %rgb%204;177;133m         ██    %xf%██    %rgb%204;177;133m██        %xlorange%    ██      '
   '%xlorange%██    ██  %xlorange%██    ██  %xlorange%    ██      %xlorange%████████  %xlorange%███████     '
   '%rgb%204;177;133m██    %rgb%204;177;133m██    %rgb%204;177;133m██    ')),
 ((3,
   ' %rgb%204;177;133m         ██    %rgb%204;177;133m██    %xf%██        %xlorange%██████████  '
   '%xlorange%██████    %xlorange%  ████    %xlorange%██      ██  %xlorange%████████  %xlorange%██          '
   '%rgb%204;177;133m██    %rgb%204;177;133m██    %rgb%204;177;133m██    '),
  (4,
   ' %rgb%204;177;133m           ██  %rgb%204;177;133m  ██  %xf%  ██      %xlorange%    ██      '
   '%xlorange%██    ██  %xlorange%██    ██  %xlorange%██      ██  %xlorange%██        %xlorange%██          '
   '%rgb%204;177;133m  ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██  '),
  (5,
   ' %rgb%204;177;133m             ██%rgb%204;177;133m    ██%xf%    ██    %xlorange%    ██      '
   '%xlorange%██████    %xlorange%████████  %xlorange% ██    ██   %xlorange%██████    %xlorange%██          '
   '%rgb%204;177;133m    ██%rgb%204;177;133m    ██%rgb%204;177;133m    ██'),
  (6,
   ' %rgb%204;177;133m           ██  %rgb%204;177;133m  ██  %xf%  ██      %xlorange%    ██      '
   '%xlorange%██  ██    %xlorange%██    ██  %xlorange%  ██  ██    %xlorange%██        %xlorange%██          '
   '%rgb%204;177;133m  ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██  '),
  (7,
   ' %rgb%204;177;133m         ██    %rgb%204;177;133m██    %xf%██        %xlorange%    ██      '
   '%xlorange%██    ██  %xlorange%██    ██  %xlorange%    ██      %xlorange%████████  %xlorange%███████     '
   '%rgb%204;177;133m██    %rgb%204;177;133m██    %rgb%204;177;133m██    ')),
 ((3,
   ' %rgb%204;177;133m         ██    %rgb%204;177;133m██    %rgb%204;177;133m██        %xlorange%██████████  '
   '%xlorange%██████    %xlorange%  ████    %xlorange%██      ██  %xlorange%████████  %xlorange%██          '
   '%xf%██    %rgb%204;177;133m██    %rgb%204;177;133m██    '),
  (4,
   ' %rgb%204;177;133m           ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██      %xlorange%    ██      '
   '%xlorange%██    ██  %xlorange%██    ██  %xlorange%██      ██  %xlorange%██        %xlorange%██          '
   '%xf%  ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██  '),
  (5,
   ' %rgb%204;177;133m             ██%rgb%204;177;133m    ██%rgb%204;177;133m    ██    %xlorange%    ██      '
   '%xlorange%██████    %xlorange%████████  %xlorange% ██    ██   %xlorange%██████    %xlorange%██          '
   '%xf%    ██%rgb%204;177;133m    ██%rgb%204;177;133m    ██'),
  (6,
   ' %rgb%204;177;133m           ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██      %xlorange%    ██      '
   '%xlorange%██  ██    %xlorange%██    ██  %xlorange%  ██  ██    %xlorange%██        %xlorange%██          '
   '%xf%  ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██  '),
  (7,
   ' %rgb%204;177;133m         ██    %rgb%204;177;133m██    %rgb%204;177;133m██        %xlorange%    ██      '
   '%xlorange%██    ██  %xlorange%██    ██  %xlorange%    ██      %xlorange%████████  %xlorange%███████     '
   '%xf%██    %rgb%204;177;133m██    %rgb%204;177;133m██    ')),
 ((3,
   ' %rgb%204;177;133m         ██    %rgb%204;177;133m██    %rgb%204;177;133m██        %xlorange%██████████  '
   '%xlorange%██████    %xlorange%  ████    %xlorange%██      ██  %xlorange%████████  %xlorange%██          '
   '%rgb%204;177;133m██    %xf%██    %rgb%204;177;133m██    '),
  (4,
   ' %rgb%204;177;133m           ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██      %xlorange%    ██      '
   '%xlorange%██    ██  %xlorange%██    ██  %xlorange%██      ██  %xlorange%██        %xlorange%██          '
   '%rgb%204;177;133m  ██  %xf%  ██  %rgb%204;177;133m  ██  '),
  (5,
   ' %rgb%204;177;133m             ██%rgb%204;177;133m    ██%rgb%204;177;133m    ██    %xlorange%    ██      '
   '%xlorange%██████    %xlorange%████████  %xlorange% ██    ██   %xlorange%██████    %xlorange%██          '
   '%rgb%204;177;133m    ██%xf%    ██%rgb%204;177;133m    ██'),
  (6,
   ' %rgb%204;177;133m           ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██      %xlorange%    ██      '
   '%xlorange%██  ██    %xlorange%██    ██  %xlorange%  ██  ██    %xlorange%██        %xlorange%██          '
   '%rgb%204;177;133m  ██  %xf%  ██  %rgb%204;177;133m  ██  '),
  (7,
   ' %rgb%204;177;133m         ██    %rgb%204;177;133m██    %rgb%204;177;133m██        %xlorange%    ██      '
   '%xlorange%██    ██  %xlorange%██    ██  %xlorange%    ██      %xlorange%████████  %xlorange%███████     '
   '%rgb%204;177;133m██    %xf%██    %rgb%204;177;133m██    ')),
 ((3,
   ' %rgb%204;177;133m         ██    %rgb%204;177;133m██    %rgb%204;177;133m██        %xlorange%██████████  '
   '%xlorange%██████    %xlorange%  ████    %xlorange%██      ██  %xlorange%████████  %xlorange%██          '
   '%rgb%204;177;133m██    %rgb%204;177;133m██    %xf%██    '),
  (4,
   ' %rgb%204;177;133m           ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██      %xlorange%    ██      '
   '%xlorange%██    ██  %xlorange%██    ██  %xlorange%██      ██  %xlorange%██        %xlorange%██          '
   '%rgb%204;177;133m  ██  %rgb%204;177;133m  ██  %xf%  ██  '),
  (5,
   ' %rgb%204;177;133m             ██%rgb%204;177;133m    ██%rgb%204;177;133m    ██    %xlorange%    ██      '
   '%xlorange%██████    %xlorange%████████  %xlorange% ██    ██   %xlorange%██████    %xlorange%██          '
   '%rgb%204;177;133m    ██%rgb%204;177;133m    ██%xf%    ██'),
  (6,
   ' %rgb%204;177;133m           ██  %rgb%204;177;133m  ██  %rgb%204;177;133m  ██      %xlorange%    ██      '
   '%xlorange%██  ██    %xlorange%██    ██  %xlorange%  ██  ██    %xlorange%██        %xlorange%██          '
   '%rgb%204;177;133m  ██  %rgb%204;177;133m  ██  %xf%  ██  '),
  (7,
   ' %rgb%204;177;133m         ██    %rgb%204;177;133m██    %rgb%204;177;133m██        %xlorange%    ██      '
   '%xlorange%██    ██  %xlorange%██    ██  %xlorange%    ██      %xlorange%████████  %xlorange%███████     '
   '%rgb%204;177;133m██    %rgb%204;177;133m██    %xf%██    ')))
CITY_TITLE_FRAMES = (((3,
   4,
   '%xe%%bold%                         ____        _   _   _             %x8%    '
   '%x2%%rgb%208;255;188m%xe%%bold% ____                  _     %reset%'),
  (4,
   4,
   '%xlyellow%%bold%                        | __ )  __ _| |_| |_| | ___  ___   %x8%    '
   '%x2%%rgb%208;255;188m%xe%%bold%| __ )  ___ _ __   ___| |__  %reset%'),
  (5,
   4,
   '%xlyellow%%bold%                        |  _ \\ / _` | __| __| |/ _ \\/ __|  '
   "%x2%%rgb%255;254;200mo   %x2%%rgb%208;255;188m%xe%%bold%|  _ \\ / _ \\ '_ \\ / __| '_ \\ "
   '%reset%       '),
  (6,
   4,
   '%xlyellow%%bold%                        | |_) | (_| | |_| |_| |  __/\\__ \\  '
   '%x2%%rgb%255;254;200m f  %x2%%rgb%208;255;188m%xe%%bold%| |_) |  __/ | | | (__| | | |%reset%'),
  (7,
   4,
   '%xlyellow%%bold%                        |____/ \\__,_|\\__|\\__|_|\\___||___/  %x8%    '
   '%x2%%rgb%208;255;188m%xlyellow%%bold%|____/ \\___|_| |_|\\___|_| |_|%reset%')),
 ((3,
   4,
   '%xe%%bold%                         ____        _   _   _             %x8%    '
   '%x2%%rgb%208;255;188m%xe%%bold% ____                  _     %reset%'),
  (4,
   4,
   '%xe%%bold%                        | __ )  __ _| |_| |_| | ___  ___   %x8%    '
   '%x2%%rgb%208;255;188m%xe%%bold%| __ )  ___ _ __   ___| |__  %reset%'),
  (5,
   4,
   '%xlyellow%%bold%                        |  _ \\ / _` | __| __| |/ _ \\/ __|  '
   "%x2%%rgb%255;254;200mo   %x2%%rgb%208;255;188m%xe%%bold%|  _ \\ / _ \\ '_ \\ / __| '_ \\ "
   '%reset%       '),
  (6,
   4,
   '%xlyellow%%bold%                        | |_) | (_| | |_| |_| |  __/\\__ \\  '
   '%x2%%rgb%255;254;200m f  %x2%%rgb%208;255;188m%xlyellow%%bold%| |_) |  __/ | | | (__| | | '
   '|%reset%'),
  (7,
   4,
   '%xlyellow%%bold%                        |____/ \\__,_|\\__|\\__|_|\\___||___/  %x8%    '
   '%x2%%rgb%208;255;188m%xlyellow%%bold%|____/ \\___|_| |_|\\___|_| |_|%reset%')),
 ((3,
   4,
   '%xe%%bold%                         ____        _   _   _             %x8%    '
   '%x2%%rgb%208;255;188m%xe%%bold% ____                  _     %reset%'),
  (4,
   4,
   '%xe%%bold%                        | __ )  __ _| |_| |_| | ___  ___   %x8%    '
   '%x2%%rgb%208;255;188m%xe%%bold%| __ )  ___ _ __   ___| |__  %reset%'),
  (5,
   4,
   '%xe%%bold%                        |  _ \\ / _` | __| __| |/ _ \\/ __|  %x2%%rgb%255;254;200mo   '
   "%x2%%rgb%208;255;188m%xlyellow%%bold%|  _ \\ / _ \\ '_ \\ / __| '_ \\ %reset%       "),
  (6,
   4,
   '%xlyellow%%bold%                        | |_) | (_| | |_| |_| |  __/\\__ \\  '
   '%x2%%rgb%255;254;200m f  %x2%%rgb%208;255;188m%xlyellow%%bold%| |_) |  __/ | | | (__| | | '
   '|%reset%'),
  (7,
   4,
   '%xlyellow%%bold%                        |____/ \\__,_|\\__|\\__|_|\\___||___/  %x8%    '
   '%x2%%rgb%208;255;188m%xlyellow%%bold%|____/ \\___|_| |_|\\___|_| |_|%reset%')),
 ((3,
   4,
   '%xlyellow%%bold%                         ____        _   _   _             %x8%    '
   '%x2%%rgb%208;255;188m%xe%%bold% ____                  _     %reset%'),
  (4,
   4,
   '%xe%%bold%                        | __ )  __ _| |_| |_| | ___  ___   %x8%    '
   '%x2%%rgb%208;255;188m%xlyellow%%bold%| __ )  ___ _ __   ___| |__  %reset%'),
  (5,
   4,
   '%xe%%bold%                        |  _ \\ / _` | __| __| |/ _ \\/ __|  %x2%%rgb%255;254;200mo   '
   "%x2%%rgb%208;255;188m%xlyellow%%bold%|  _ \\ / _ \\ '_ \\ / __| '_ \\ %reset%       "),
  (6,
   4,
   '%xe%%bold%                        | |_) | (_| | |_| |_| |  __/\\__ \\  %x2%%rgb%255;254;200m '
   'f  %x2%%rgb%208;255;188m%xlyellow%%bold%| |_) |  __/ | | | (__| | | |%reset%'),
  (7,
   4,
   '%xlyellow%%bold%                        |____/ \\__,_|\\__|\\__|_|\\___||___/  %x8%    '
   '%x2%%rgb%208;255;188m%xe%%bold%|____/ \\___|_| |_|\\___|_| |_|%reset%')),
 ((3,
   4,
   '%xlyellow%%bold%                         ____        _   _   _             %x8%    '
   '%x2%%rgb%208;255;188m%xlyellow%%bold% ____                  _     %reset%'),
  (4,
   4,
   '%xlyellow%%bold%                        | __ )  __ _| |_| |_| | ___  ___   %x8%    '
   '%x2%%rgb%208;255;188m%xlyellow%%bold%| __ )  ___ _ __   ___| |__  %reset%'),
  (5,
   4,
   '%xe%%bold%                        |  _ \\ / _` | __| __| |/ _ \\/ __|  %x2%%rgb%255;254;200mo   '
   "%x2%%rgb%208;255;188m%xlyellow%%bold%|  _ \\ / _ \\ '_ \\ / __| '_ \\ %reset%       "),
  (6,
   4,
   '%xe%%bold%                        | |_) | (_| | |_| |_| |  __/\\__ \\  %x2%%rgb%255;254;200m '
   'f  %x2%%rgb%208;255;188m%xe%%bold%| |_) |  __/ | | | (__| | | |%reset%'),
  (7,
   4,
   '%xe%%bold%                        |____/ \\__,_|\\__|\\__|_|\\___||___/  %x8%    '
   '%x2%%rgb%208;255;188m%xe%%bold%|____/ \\___|_| |_|\\___|_| |_|%reset%')),
 ((3,
   4,
   '%xlyellow%%bold%                         ____        _   _   _             %x8%    '
   '%x2%%rgb%208;255;188m%xlyellow%%bold% ____                  _     %reset%'),
  (4,
   4,
   '%xlyellow%%bold%                        | __ )  __ _| |_| |_| | ___  ___   %x8%    '
   '%x2%%rgb%208;255;188m%xlyellow%%bold%| __ )  ___ _ __   ___| |__  %reset%'),
  (5,
   4,
   '%xlyellow%%bold%                        |  _ \\ / _` | __| __| |/ _ \\/ __|  '
   "%x2%%rgb%255;254;200mo   %x2%%rgb%208;255;188m%xe%%bold%|  _ \\ / _ \\ '_ \\ / __| '_ \\ "
   '%reset%       '),
  (6,
   4,
   '%xe%%bold%                        | |_) | (_| | |_| |_| |  __/\\__ \\  %x2%%rgb%255;254;200m '
   'f  %x2%%rgb%208;255;188m%xe%%bold%| |_) |  __/ | | | (__| | | |%reset%'),
  (7,
   4,
   '%xe%%bold%                        |____/ \\__,_|\\__|\\__|_|\\___||___/  %x8%    '
   '%x2%%rgb%208;255;188m%xe%%bold%|____/ \\___|_| |_|\\___|_| |_|%reset%')),
 ((3,
   4,
   '%xlyellow%%bold%                         ____        _   _   _             %x8%    '
   '%x2%%rgb%208;255;188m%xlyellow%%bold% ____                  _     %reset%'),
  (4,
   4,
   '%xlyellow%%bold%                        | __ )  __ _| |_| |_| | ___  ___   %x8%    '
   '%x2%%rgb%208;255;188m%xe%%bold%| __ )  ___ _ __   ___| |__  %reset%'),
  (5,
   4,
   '%xlyellow%%bold%                        |  _ \\ / _` | __| __| |/ _ \\/ __|  '
   "%x2%%rgb%255;254;200mo   %x2%%rgb%208;255;188m%xe%%bold%|  _ \\ / _ \\ '_ \\ / __| '_ \\ "
   '%reset%       '),
  (6,
   4,
   '%xlyellow%%bold%                        | |_) | (_| | |_| |_| |  __/\\__ \\  '
   '%x2%%rgb%255;254;200m f  %x2%%rgb%208;255;188m%xe%%bold%| |_) |  __/ | | | (__| | | |%reset%'),
  (7,
   4,
   '%xe%%bold%                        |____/ \\__,_|\\__|\\__|_|\\___||___/  %x8%    '
   '%x2%%rgb%208;255;188m%xe%%bold%|____/ \\___|_| |_|\\___|_| |_|%reset%')),
 ((3,
   4,
   '%xlyellow%%bold%                         ____        _   _   _             %x8%    '
   '%x2%%rgb%208;255;188m%xe%%bold% ____                  _     %reset%'),
  (4,
   4,
   '%xlyellow%%bold%                        | __ )  __ _| |_| |_| | ___  ___   %x8%    '
   '%x2%%rgb%208;255;188m%xe%%bold%| __ )  ___ _ __   ___| |__  %reset%'),
  (5,
   4,
   '%xlyellow%%bold%                        |  _ \\ / _` | __| __| |/ _ \\/ __|  '
   "%x2%%rgb%255;254;200mo   %x2%%rgb%208;255;188m%xe%%bold%|  _ \\ / _ \\ '_ \\ / __| '_ \\ "
   '%reset%       '),
  (6,
   4,
   '%xlyellow%%bold%                        | |_) | (_| | |_| |_| |  __/\\__ \\  '
   '%x2%%rgb%255;254;200m f  %x2%%rgb%208;255;188m%xe%%bold%| |_) |  __/ | | | (__| | | |%reset%'),
  (7,
   4,
   '%xlyellow%%bold%                        |____/ \\__,_|\\__|\\__|_|\\___||___/  %x8%    '
   '%x2%%rgb%208;255;188m%xe%%bold%|____/ \\___|_| |_|\\___|_| |_|%reset%')))


def _key_display(bind, action):
    display = getattr(bind, f"{action}_display", None)
    if display:
        return str(display)
    return str(getattr(bind, action, "")).strip().upper()


def _confirm_hint(bind):
    configured = str(bind.confirm).lower()
    if configured in {"enter", "return", "left", "arrowleft"}:
        return "Enter"
    return f"Enter/{_key_display(bind, 'confirm')}"


def _back_hint(bind):
    configured = str(bind.back).lower()
    if configured in {"left", "arrowleft"}:
        return "B/Esc"
    key = _key_display(bind, "back")
    if configured in {"esc", "escape"}:
        return key
    return f"{key}/Esc"


def _paint_markup(markup):
    from Scripts.functions import (
        bind, bold, italic, reset, unbold, rgb, rgback,
        x0, x1, x2, x3, x4, x5, x6, x7, x8, x9,
        xa, xb, xc, xd, xe, xf,
        xb0, xb1, xb2, xb3, xb4, xb5, xb6, xb7,
        xb8, xb9, xba, xbb, xbc, xbd, xbe, xbf,
        xlred, xlorange, xlyellow,
    )

    colors = {
        "bold": bold, "italic": italic, "reset": reset, "unbold": unbold,
        "x0": x0, "x1": x1, "x2": x2, "x3": x3, "x4": x4,
        "x5": x5, "x6": x6, "x7": x7, "x8": x8, "x9": x9,
        "xa": xa, "xb": xb, "xc": xc, "xd": xd, "xe": xe, "xf": xf,
        "xb0": xb0, "xb1": xb1, "xb2": xb2, "xb3": xb3,
        "xb4": xb4, "xb5": xb5, "xb6": xb6, "xb7": xb7,
        "xb8": xb8, "xb9": xb9, "xba": xba, "xbb": xbb,
        "xbc": xbc, "xbd": xbd, "xbe": xbe, "xbf": xbf,
        "xlred": xlred, "xlorange": xlorange, "xlyellow": xlyellow,
    }

    def replace(match):
        constructor, values, name = match.groups()
        if constructor:
            if not values:
                return ""
            red, green, blue = (int(value) for value in values[:-1].split(";"))
            return rgb(red, green, blue) if constructor.lower() == "rgb" else rgback(red, green, blue)
        if name.lower() == "d_return":
            return _confirm_hint(bind)
        if name.lower() == "b_return":
            return _back_hint(bind)
        return colors.get(name.lower(), "")

    pattern = re.compile(r"%(?:(rgb|rgback)%(\d+;\d+;\d+m)?|([A-Za-z][A-Za-z0-9_]*)%)", re.IGNORECASE)
    return pattern.sub(replace, markup)


def _write_at(row, column, markup):
    from Scripts.functions import reset

    print(f"\x1b[{row};{column}H{_paint_markup(markup)}{reset}\x1b[K", end="")


def _batch_center(text, row, color, offset=-1):
    from Scripts.functions import visible_len

    column = max(1, (126 - visible_len(text)) // 2 + offset)
    _write_at(row, column, f"{color}{text}")


def _draw_map(selected):
    from Scripts.functions import bind, cls, x7

    cls()
    for offset, line in enumerate(MAP_FOREST):
        _write_at(2 + offset, 1, line)
    for offset, line in enumerate(MAP_CARDS[selected]):
        _write_at(19 + offset, 1, line)
    _batch_center("Please select where you want to fast travel from here.", 17, x7)
    confirm_hint = _confirm_hint(bind)
    back_hint = _back_hint(bind)
    _batch_center(f"Use A/D or Left/Right to cycle; press {confirm_hint} to select.", 18, x7)
    for offset, line in enumerate(MAP_PANEL):
        _write_at(26 + offset, 1, line)
    for row, column, line in (
        (29, 29, "%xa%%RGBack%2;46;31m%bold%Looks good - select it!"),
        (30, 32, f"%xa%%RGBack%2;46;31m%italic% › press {confirm_hint} ‹"),
        (29, 74, "%xc%%RGBack%49;19;20m%bold%Never mind, I'm staying!"),
        (30, 79, f"%xc%%RGBack%49;19;20m%italic% › press {back_hint} ‹"),
    ):
        _write_at(row, column, line)
    print("\x1b[0m", end="", flush=True)


def _draw_confirmation(selected_city):
    from Scripts.functions import cls, x7

    cls()
    forest = MAP_CURRENT_RED if selected_city == 0 else MAP_CURRENT_GREEN
    for offset, line in enumerate(forest):
        _write_at(2 + offset, 1, line)
    for offset, line in enumerate(MAP_CURRENT_CARD):
        _write_at(19 + offset, 1, line)
    destination = MAP_NEWFAIR_DESTINATION if selected_city == 0 else MAP_CITY_DESTINATION
    for row, column, line in destination:
        _write_at(row, column, line)
    panel = MAP_NEWFAIR_PANEL if selected_city == 0 else MAP_CITY_PANEL
    for offset, line in enumerate(panel):
        _write_at(25 + offset, 1, line)
    actions = MAP_NEWFAIR_ACTIONS if selected_city == 0 else MAP_CITY_ACTIONS
    for row, column, line in actions:
        _write_at(row, column, line)
    if selected_city == 0:
        _batch_center("Great! You've chosen Newfair to be your travel destination.", 17, x7)
        _batch_center("However, what you might not realize is that you are actually there already. You can't take a train for 0 meters.", 18, x7)
    else:
        _batch_center("You've selected Evergreen City as your destination.", 17, x7)
        _batch_center("If you want to select another place, please return to the main map.", 18, x7)
    print("\x1b[0m", end="", flush=True)


def _mouse_card(event):
    if not isinstance(event, dict) or event.get("event") != "down" or event.get("button") != "left":
        return None
    x, y = event.get("x", -1), event.get("y", -1)
    if 36 <= x < 62 and 18 <= y < 23:
        return 0
    if 64 <= x < 94 and 18 <= y < 23:
        return 1
    return None


def _back_key(pressed, bind):
    if not isinstance(pressed, str):
        return False
    lowered = pressed.lower()
    if lowered in {"left", "arrowleft"}:
        return False
    return lowered in {"b", "esc", "escape", "backspace", str(bind.back).lower()}


def _confirm_key(pressed, bind):
    if not isinstance(pressed, str):
        return False
    lowered = pressed.lower()
    if lowered in {"left", "arrowleft"}:
        return False
    return lowered in {"enter", "return", "", "space", " ", str(bind.confirm).lower()}


def _wait_for_locked_confirmation(mouse, bind):
    while True:
        action = key(mouse=mouse, hover=True)
        if isinstance(action, dict):
            if (
                action.get("event") == "down"
                and action.get("button") == "left"
                and 70 <= action.get("x", -1) < 110
                and action.get("y", -1) == 28
            ):
                return
            continue
        if _confirm_key(action, bind) or _back_key(action, bind):
            return


def _ride_train():
    from Scripts.functions import (
        animation_sleep, animations_enabled, cls, reset, sound,
        xb8, x7, xf, xa, xba, rgback,
    )

    if animations_enabled():
        for offset in range(17):
            top, bottom = 1 + offset, 33 - offset
            print(f"\x1b[{top};1H{' ' * 126}\x1b[{bottom};1H{' ' * 126}", end="", flush=True)
            animation_sleep(0.025)
    cls()
    sound("train_ride_n1")
    progress = 0
    location = 1
    reverse = False
    title_mode = 0
    draw_frames = animations_enabled()

    def draw_frame():
        from Scripts.functions import reset, visible_len

        for row, line in TRAIN_TITLE_MODES[title_mode]:
            _write_at(row, 1, line)
        for offset, line in enumerate(TRAIN_CAR):
            row = 10 + offset
            painted = _paint_markup(line)
            width = visible_len(painted)
            padding = max(0, 127 - location - width)
            print(f"\x1b[{row};{location}H{painted}{' ' * padding}{reset}", end="")
        _write_at(27, 1, "%x8%%bold%------------------------------------------------------------------------------------------------------------------------------")
        percentage = f"{min(progress, 100):03d}"
        for row, mode in ((30, "#3"), (31, "#4")):
            print(f"\x1b[{row};1H\x1b{mode}{xb8}{x7}{xf}\x1b[1m {percentage}% {rgback(20, 20, 20)}{' ' * 56}{reset}", end="")
            bar_width = min(57, min(progress, 100) * 10000000 // 17543859)
            if bar_width:
                print(f"\x1b[{row};7H{xa}{xba}{' ' * bar_width}{reset}", end="")
        print("\x1b[0m", end="", flush=True)

    if draw_frames:
        draw_frame()
    ticks = 0
    while progress < 100:
        ticks += 1
        progress = min(100, progress + random.randrange(4))
        location += 1
        if location >= 48:
            reverse = True
        if location <= 25:
            reverse = False
        if reverse:
            location -= 3
        title_mode = (title_mode + 1) % len(TRAIN_TITLE_MODES)
        if draw_frames:
            draw_frame()
            animation_sleep(0.035)
        if ticks > 300:
            progress = 100
    if not draw_frames:
        draw_frame()
    print("\x1b[30;1H\x1b#5\x1b[31;1H\x1b#5", end="", flush=True)
    sound("confirm")


def _draw_city_title(frame):
    for row, column, line in CITY_TITLE_FRAMES[frame % len(CITY_TITLE_FRAMES)]:
        _write_at(row, column, line)
    print("\x1b[0m", end="", flush=True)


def evergreen_city():
    from Scripts.Screens.main_menu import mainmenu
    from Scripts.functions import animations_enabled, bind, game, italic, setting, sound, x7, xf

    _batch_center("Evergreen City - the absolute center of technological advancements - welcomes you. Take a look around!", 9, xf + italic, offset=0)
    for row, column, line in CITY_ART:
        _write_at(row, column, line)
    _draw_city_title(0)
    for row, column, line in CITY_LABELS:
        _write_at(row, column, line)
    _batch_center(f"Press {_back_hint(bind)} to return to the main menu.", 35, x7, offset=0)
    print("\x1b[0m", end="", flush=True)
    sound("CROSSFADE night_3 0.9")
    frame = 0
    mouse = getattr(setting, "mouse_controls", False)
    while True:
        pressed = key(timeout=0.35 if animations_enabled() else None, mouse=mouse, hover=True)
        if pressed == "TIMEOUT":
            frame = (frame + 1) % len(CITY_TITLE_FRAMES)
            _draw_city_title(frame)
            continue
        if isinstance(pressed, dict):
            continue
        if not isinstance(pressed, str):
            continue
        if _back_key(pressed, bind):
            sound(f"CROSSFADE {getattr(game, 'house_music', 'night_3')} 0.8")
            game.goto = mainmenu
            return
        # Batch's three city labels are visible placeholders for now.
        if pressed.lower() in ("1", "2", "3"):
            continue


def travel_map():
    from Scripts.Screens.main_menu import mainmenu
    from Scripts.functions import bind, game, setting, sound

    selected = 0
    mouse = getattr(setting, "mouse_controls", False)
    while True:
        _draw_map(selected)
        while True:
            pressed = key(mouse=mouse, hover=True)
            if isinstance(pressed, dict):
                clicked = _mouse_card(pressed)
                if clicked is not None:
                    selected = clicked
                    if selected == 0:
                        sound("map_locked")
                        _draw_confirmation(0)
                        _wait_for_locked_confirmation(mouse, bind)
                        break
                    sound("map_switch2")
                    _draw_confirmation(1)
                    pressed = "confirm"
                else:
                    continue
            if not isinstance(pressed, str):
                continue
            lowered = pressed.lower()
            if _back_key(pressed, bind):
                game.goto = mainmenu
                return
            if lowered in ("a", "left"):
                if selected:
                    selected = 0
                    sound("map_switch1")
                    break
                continue
            if lowered in ("d", "right"):
                if not selected:
                    selected = 1
                    sound("map_switch2")
                    break
                continue
            if _confirm_key(pressed, bind):
                if selected == 0:
                    sound("map_locked")
                    _draw_confirmation(0)
                    _wait_for_locked_confirmation(mouse, bind)
                    break
                _draw_confirmation(1)
                pressed = "confirm"
            if pressed == "confirm":
                while True:
                    action = key(mouse=mouse, hover=True)
                    if isinstance(action, dict):
                        if action.get("event") == "down" and action.get("button") == "left":
                            x, y = action.get("x", -1), action.get("y", -1)
                            if 28 <= x < 63 and y == 28:
                                action = "enter"
                            elif 70 <= x < 110 and y == 28:
                                action = "b"
                            else:
                                continue
                        else:
                            continue
                    if not isinstance(action, str):
                        continue
                    if _back_key(action, bind):
                        break
                    if _confirm_key(action, bind):
                        _ride_train()
                        game.goto = evergreen_city
                        return
                break
